> 本项目是把Microsoft/graphrag中的结果构建可视化的neo4j数据库

## neo4j

Cypher® 子句 `CREATE`

![graph simple arr](http://cdn.cscat.cn/markdown/graph_simple-arr.svg)

```bash
CREATE (:Person:Actor {name: 'Tom Hanks', born: 1956})-[:ACTED_IN {roles: ['Forrest']}]->(:Movie {title: 'Forrest Gump', released: 1994})<-[:DIRECTED]-(:Person {name: 'Robert Zemeckis', born: 1951})
```

创建节点

```bash
CREATE (:Person:Actor {name: 'Tom Hanks', born: 1956})
```

## docker 安装 neo4j

```bash
docker run \
    --name my-neo4j \
    -p 7474:7474 -p 7687:7687 \
    -v ~/docker/neo4j/data:/data \
    -v ~/docker/neo4j/host/logs:/logs \
    -v ~/docker/neo4j/import:/var/lib/neo4j/import \
    -v ~/docker/neo4j/plugins:/plugins \
    --env NEO4J_AUTH=neo4j/12345678 \
    -d \
    neo4j:community
```

## 创建neo4j数据

### 创建实体

`entities.parquet` 字段有 `id``title` `type` `description` `text_units_id` `frequency``degree` 

可以和社区拼接起来后再加一个 `level` `community` 

```bash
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

entity_df['community'] = entity_df['community'].astype(int)
entity_df['level'] = entity_df['level'].astype(int)

# 重命名列
entity_df = entity_df.rename(columns={
    'human_community': 'community',
})

entity_df.head()
```



`type` 作为 `label` 其他都作为属性 

### 创建关系

`relationships.parquet` 中有 `id` `source` `target` `descrition` `weight` `combined_degree` `text_unit_ids`

> 其中关系表中的 `source` 和 `target` 是实体表中的 `title`

现根据 `source` `target` 找出实体，然后添加关系统一为 `:TEXT` 然后其他都是属性