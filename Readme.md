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

