"""
快速测试 Neo4j 连接
"""

import os
from dotenv import load_dotenv
from py2neo import Graph

# 加载环境变量
load_dotenv()

NEO4J_URI = os.getenv('NEO4J_URI', 'bolt://localhost:7687')
NEO4J_USER = os.getenv('NEO4J_USER', 'neo4j')
NEO4J_PASSWORD = os.getenv('NEO4J_PASSWORD', 'password')

print("测试 Neo4j 连接...")
print(f"URI: {NEO4J_URI}")
print(f"用户: {NEO4J_USER}")

try:
    graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    # 测试查询
    result = graph.run("RETURN 'Connection successful!' as message, timestamp() as time").data()
    print("\n✅ 连接成功！")
    print(f"消息: {result[0]['message']}")
    
    # 显示现有节点统计
    stats = graph.run("""
        MATCH (n)
        RETURN labels(n)[0] as type, count(n) as count
        ORDER BY count DESC
    """).data()
    
    if stats:
        print("\n当前数据库中的节点:")
        for stat in stats:
            print(f"  - {stat['type']}: {stat['count']} 个")
    else:
        print("\n数据库为空，可以开始导入数据")
    
except Exception as e:
    print(f"\n❌ 连接失败: {e}")
    print("\n建议操作:")
    print("1. 检查 Neo4j 服务是否运行: neo4j status")
    print("2. 验证用户名和密码是否正确")
    print("3. 确认 .env 文件配置正确")
