"""
测试药物分类功能
"""
import sys
import os
import requests
import json

# 测试API
BASE_URL = "http://localhost:5000"

def test_drug_api():
    """测试药物API的分类功能"""
    
    print("=" * 60)
    print("🧪 测试药物分类API")
    print("=" * 60)
    
    try:
        # 1. 测试获取药物列表（无搜索）
        print("\n1️⃣  测试获取药物列表（第1页，20条）")
        response = requests.get(f"{BASE_URL}/api/drugs", params={
            'page': 1,
            'per_page': 20
        })
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                drugs = data['data']['drugs']
                pagination = data['data']['pagination']
                
                print(f"✓ 成功获取 {len(drugs)} 条药物")
                print(f"  总数: {pagination['total']}")
                print(f"  页数: {pagination['pages']}")
                
                # 检查groups字段格式
                if drugs:
                    first_drug = drugs[0]
                    print(f"\n  第一个药物:")
                    print(f"    名称: {first_drug['name']}")
                    print(f"    ID: {first_drug['drugbank_id']}")
                    print(f"    Groups: {first_drug['groups']} (类型: {type(first_drug['groups']).__name__})")
                    
                    # 统计分类
                    approved = 0
                    withdrawn = 0
                    investigational = 0
                    
                    for drug in drugs:
                        groups = drug['groups']
                        if isinstance(groups, list):
                            if 'withdrawn' in groups:
                                withdrawn += 1
                            elif 'approved' in groups:
                                approved += 1
                            else:
                                investigational += 1
                    
                    print(f"\n  当前页分类统计:")
                    print(f"    认证药物: {approved}")
                    print(f"    撤回药物: {withdrawn}")
                    print(f"    实验药物: {investigational}")
            else:
                print(f"✗ API返回错误: {data.get('error')}")
        else:
            print(f"✗ HTTP错误: {response.status_code}")
            print(f"  响应: {response.text}")
        
        # 2. 测试搜索功能
        print("\n2️⃣  测试搜索功能（关键词: cold）")
        response = requests.get(f"{BASE_URL}/api/drugs", params={
            'page': 1,
            'per_page': 10,
            'search': 'cold'
        })
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                drugs = data['data']['drugs']
                print(f"✓ 搜索到 {len(drugs)} 条结果")
                
                if drugs:
                    print(f"\n  搜索结果示例:")
                    for i, drug in enumerate(drugs[:3], 1):
                        print(f"    {i}. {drug['name']} - Groups: {drug['groups']}")
            else:
                print(f"✗ 搜索失败: {data.get('error')}")
        else:
            print(f"✗ HTTP错误: {response.status_code}")
        
        # 3. 测试不同的groups值
        print("\n3️⃣  检查不同药物的groups值")
        response = requests.get(f"{BASE_URL}/api/drugs", params={
            'page': 1,
            'per_page': 50
        })
        
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                drugs = data['data']['drugs']
                
                groups_examples = {}
                for drug in drugs:
                    groups_key = str(drug['groups'])
                    if groups_key not in groups_examples:
                        groups_examples[groups_key] = drug['name']
                
                print(f"\n  发现的不同groups值（前10种）:")
                for i, (groups_str, name) in enumerate(list(groups_examples.items())[:10], 1):
                    print(f"    {i}. {groups_str} (示例: {name})")
        
        print("\n" + "=" * 60)
        print("✅ 测试完成")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_drug_api()
