import pandas as pd
from neo4j import GraphDatabase
import yaml
import logging
from tqdm import tqdm

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Neo4jDataLoader:
    def __init__(self, config_path="config.yaml"):
        # 读取配置文件
        with open(config_path, 'r', encoding='utf-8') as file:
            self.config = yaml.safe_load(file)

        # 初始化Neo4j驱动
        neo4j_config = self.config['neo4j']
        self.driver = GraphDatabase.driver(
            neo4j_config['uri'],
            auth=(neo4j_config['username'], neo4j_config['password'])
        )
        self.database = neo4j_config.get('database', 'neo4j')
        self.batch_size = self.config['batch'].get('batch_size', 1000)

    def close(self):
        self.driver.close()

    def load_entities(self):
        """加载并创建实体"""
        logger.info("开始加载实体数据...")

        # 读取实体数据
        entity_file = self.config['data']['entities_file']
        entity_df = pd.read_parquet(entity_file)

        community_file = self.config['data']['communities_file']
        community_df = pd.read_parquet(community_file)

        # 首先将 entity_ids 展开，每个entity_id单独一行
        community_expanded = community_df.explode('entity_ids')
        community_expanded = community_expanded.rename(columns={'human_readable_id': 'human_community'})

        # 然后与 entity_df 合并
        entity_df = entity_df.merge(
            community_expanded[['entity_ids', 'human_community', 'level']],
            left_on='id',
            right_on='entity_ids',
            how='left'
        )

        # 重命名列
        entity_df = entity_df.rename(columns={
            'human_community': 'community',
        })

        # 删除 type 为空的
        entity_df = entity_df[entity_df['type'] != '']

        logger.info(f"共读取 {len(entity_df)} 个实体")

        # 批量创建实体
        with self.driver.session(database=self.database) as session:
            for i in tqdm(range(0, len(entity_df), self.batch_size)):
                batch_df = entity_df.iloc[i:i + self.batch_size]

                # 构建批量创建查询 - 使用动态标签
                query = """
                UNWIND $entities AS entity
                CALL apoc.create.node([entity.type], {
                    id: entity.id,
                    title: entity.title,
                    description: entity.description,
                    text_units_id: entity.text_units_id,
                    frequency: entity.frequency,
                    degree: entity.degree,
                    community: entity.community,
                    level: entity.level
                }) YIELD node
                RETURN count(node)
                """

                entities_data = batch_df.to_dict('records')
                session.run(query, entities=entities_data)

        logger.info("实体数据导入完成")

    def load_relationships(self):
        """加载并创建关系"""
        logger.info("开始加载关系数据...")

        # 读取关系数据
        relationship_file = self.config['data']['relationships_file']
        relationship_df = pd.read_parquet(relationship_file)

        logger.info(f"共读取 {len(relationship_df)} 条关系")

        # 批量创建关系
        with self.driver.session(database=self.database) as session:
            for i in tqdm(range(0, len(relationship_df), self.batch_size)):
                batch_df = relationship_df.iloc[i:i + self.batch_size]

                # 构建批量创建关系查询
                query = """
                UNWIND $relationships AS rel
                MATCH (source {title: rel.source}), (target {title: rel.target})
                CREATE (source)-[r:TEXT {
                    id: rel.id,
                    description: rel.description,
                    weight: rel.weight,
                    combined_degree: rel.combined_degree,
                    text_unit_ids: rel.text_unit_ids
                }]->(target)
                """

                relationships_data = batch_df.to_dict('records')
                session.run(query, relationships=relationships_data)

        logger.info("关系数据导入完成")

    def create_constraints(self):
        """创建约束以提高查询性能"""
        with self.driver.session(database=self.database) as session:
            # 为实体id创建唯一约束
            session.run("CREATE CONSTRAINT entity_id_unique IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE")
            # 为实体title创建索引
            session.run("CREATE INDEX entity_title_index IF NOT EXISTS FOR (e:Entity) ON (e.title)")

        logger.info("约束和索引创建完成")

    def run(self):
        """执行完整的数据加载流程"""
        try:
            # 创建约束
            self.create_constraints()

            # 加载实体
            self.load_entities()

            # 加载关系
            self.load_relationships()

            logger.info("数据导入全部完成！")

        except Exception as e:
            logger.error(f"数据导入过程中发生错误: {e}")
            raise
        finally:
            self.close()


# 使用示例
if __name__ == "__main__":
    # 初始化加载器
    loader = Neo4jDataLoader(config_path="config.yaml")

    # 执行数据加载
    loader.run()