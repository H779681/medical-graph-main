"""
测试生物医学图谱API端点
确保所有新增的API端点正常工作
"""

import requests
import json

# API基础URL
BASE_URL = "http://localhost:5000/api/graph"


def test_search_api():
    """测试搜索API"""
    print("\n" + "=" * 60)
    print("测试1: 搜索API")
    print("=" * 60)
    
    # 测试1: 搜索EGFR
    response = requests.get(f"{BASE_URL}/search", params={
        'keyword': 'EGFR',
        'limit': 10
    })
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            print(f"✓ 搜索成功")
            print(f"  - 找到 {len(data['data']['nodes'])} 个节点")
            print(f"  - 找到 {len(data['data']['links'])} 个关系")
            
            # 显示前3个节点
            for node in data['data']['nodes'][:3]:
                print(f"    • {node['name']} ({node['type']})")
        else:
            print(f"✗ 搜索失败: {data['error']}")
    else:
        print(f"✗ HTTP错误: {response.status_code}")
        print(f"  {response.text}")


def test_neighbors_api():
    """测试邻居查询API"""
    print("\n" + "=" * 60)
    print("测试2: 邻居查询API")
    print("=" * 60)
    
    # 首先获取一个节点ID
    search_response = requests.get(f"{BASE_URL}/search", params={
        'keyword': 'EGFR',
        'limit': 1
    })
    
    if search_response.status_code == 200:
        data = search_response.json()
        if data['success'] and len(data['data']['nodes']) > 0:
            node_id = data['data']['nodes'][0]['id']
            print(f"使用节点ID: {node_id}")
            
            # 查询1跳邻居
            response = requests.get(f"{BASE_URL}/node/{node_id}/neighbors", params={
                'depth': 1
            })
            
            if response.status_code == 200:
                result = response.json()
                if result['success']:
                    print(f"✓ 邻居查询成功")
                    print(f"  - 找到 {len(result['data']['nodes'])} 个邻居节点")
                    print(f"  - 找到 {len(result['data']['links'])} 个关系")
                else:
                    print(f"✗ 查询失败: {result['error']}")
            else:
                print(f"✗ HTTP错误: {response.status_code}")
        else:
            print("⊘ 跳过：未找到测试节点")
    else:
        print("⊘ 跳过：无法获取测试节点")


def test_paths_api():
    """测试路径查询API"""
    print("\n" + "=" * 60)
    print("测试3: 路径查询API")
    print("=" * 60)
    
    # 这个测试需要两个有效的节点ID
    print("⊘ 跳过：需要先导入足够的数据才能测试路径查询")
    print("  提示：运行 import_biomedical_test_data.py 后再测试")


def test_entity_detail_api():
    """测试实体详情API"""
    print("\n" + "=" * 60)
    print("测试4: 实体详情API")
    print("=" * 60)
    
    # 测试Gene类型
    response = requests.get(f"{BASE_URL}/entity/Gene/EGFR")
    
    if response.status_code == 200:
        data = response.json()
        if data['success']:
            print(f"✓ 获取实体详情成功")
            entity = data['data']
            print(f"  - 名称: {entity['name']}")
            print(f"  - 类型: {entity['type']}")
            print(f"  - 属性数量: {len(entity['properties'])}")
            print(f"  - 关系统计: {len(entity['relations_stats'])} 种关系类型")
        else:
            print(f"✗ 获取失败: {data['error']}")
    elif response.status_code == 404:
        print("⊘ 实体不存在（可能还未导入数据）")
    else:
        print(f"✗ HTTP错误: {response.status_code}")


def test_subgraph_api():
    """测试子图API"""
    print("\n" + "=" * 60)
    print("测试5: 子图API")
    print("=" * 60)
    
    # 这个测试需要有效的节点ID列表
    print("⊘ 跳过：需要先获取有效的节点ID列表")


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("生物医学图谱API测试套件")
    print("=" * 60)
    print("\n请确保后端服务正在运行 (python run.py)")
    print("=" * 60)
    
    try:
        # 检查后端是否运行
        health_check = requests.get("http://localhost:5000/")
        if health_check.status_code != 200:
            print("\n❌ 错误: 后端服务未运行或无响应")
            print("   请先运行: cd graph-backend && python run.py")
            return
        
        print("\n✓ 后端服务正常运行\n")
        
        # 运行测试
        test_search_api()
        test_neighbors_api()
        test_paths_api()
        test_entity_detail_api()
        test_subgraph_api()
        
        print("\n" + "=" * 60)
        print("测试完成")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ 错误: 无法连接到后端服务")
        print("   请检查:")
        print("   1. 后端服务是否启动 (python run.py)")
        print("   2. 端口5000是否被占用")
        print("   3. 防火墙设置")
    except Exception as e:
        print(f"\n❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
