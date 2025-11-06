## 1. 准备工作

首先，确保你的 Neo4j 已经启动并打开了 Neo4j Browser（那个网页界面）。

在顶部输入框中，我们将执行所有的操作。

---

## 2. 创建（Create）- 增

### 创建单个节点
```cypher
CREATE (p:Person {name: '张三', age: 25})
```
- `Person`：标签（相当于表名）
- `name, age`：属性（相当于字段）
- `张三, 25`：属性值

### 创建多个节点和关系
```cypher
CREATE 
   (zs:Person {name: '张三', age: 25}),
   (ls:Person {name: '李四', age: 30}),
   (zs)-[:FRIENDS {since: '2023-01-01'}]->(ls)
```
- `FRIENDS`：关系类型
- `since`：关系的属性

---

## 3. 查询（Match）- 查

### 查询所有节点
```cypher
MATCH (n) RETURN n
```

### 按标签查询
```cypher
MATCH (p:Person) RETURN p
```

### 按属性查询
```cypher
MATCH (p:Person {name: '张三'}) RETURN p
```

### 查询关系和路径
```cypher
MATCH (p1:Person)-[r:FRIENDS]->(p2:Person) 
RETURN p1.name, p2.name, r.since
```

---

## 4. 更新（Set）- 改

### 更新属性
```cypher
MATCH (p:Person {name: '张三'})
SET p.age = 26, p.city = '北京'
RETURN p
```

### 添加新属性
```cypher
MATCH (p:Person {name: '李四'})
SET p.occupation = '工程师'
```

### 添加新标签
```cypher
MATCH (p:Person {name: '张三'})
SET p:Employee
```

---

## 5. 删除（Delete）- 删

### 删除节点（必须先删除关系）
```cypher
// 先删除与该节点相关的所有关系
MATCH (p:Person {name: '张三'})-[r]-()
DELETE r

// 再删除节点
MATCH (p:Person {name: '张三'})
DELETE p
```

### 一次性删除节点和所有关系
```cypher
MATCH (p:Person {name: '李四'})
DETACH DELETE p
```

### 删除属性
```cypher
MATCH (p:Person {name: '张三'})
REMOVE p.city
```

---

## 6. 完整示例：管理一个朋友圈

让我们用一个完整的例子来练习：

```cypher
// 1. 创建朋友圈
CREATE 
   (zs:Person {name: '张三', age: 25}),
   (ls:Person {name: '李四', age: 30}),
   (ww:Person {name: '王五', age: 28}),
   (zs)-[:FRIENDS {since: '2023-01-01'}]->(ls),
   (zs)-[:FRIENDS {since: '2023-02-15'}]->(ww)

// 2. 查询张三的所有朋友
MATCH (zs:Person {name: '张三'})-[:FRIENDS]->(friend)
RETURN friend.name, friend.age

// 3. 更新张三的年龄
MATCH (p:Person {name: '张三'})
SET p.age = 26

// 4. 删除与王五的友谊（只删除关系，不删除人）
MATCH (zs:Person {name: '张三'})-[r:FRIENDS]->(ww:Person {name: '王五'})
DELETE r
```

---

## 7. 常用查询技巧

### 限制返回数量
```cypher
MATCH (p:Person) RETURN p LIMIT 10
```

### 排序
```cypher
MATCH (p:Person) RETURN p ORDER BY p.age DESC
```

### 计数
```cypher
MATCH (p:Person) RETURN count(p)
```

---

## 记住这几个核心关键词：

- **CREATE** - 创建
- **MATCH** - 查找  
- **SET** - 更新/设置
- **DELETE** - 删除
- **RETURN** - 返回结果

现在就去 Neo4j Browser 里试试吧！从 `CREATE` 开始，一步步执行这些命令，你会很快掌握的！