import requests
import time
import json

# 读取测试用的 Manim 代码
with open('01a_manim-example-create-circle.py', 'r', encoding='utf-8') as f:
    code_content = f.read()

API_BASE = "http://127.0.0.1:63616"

print("🚀 正在提交渲染任务...")
try:
    # 1. 提交任务
    response = requests.post(f"{API_BASE}/render", json={"code": code_content})
    response.raise_for_status()
    task_data = response.json()
    task_id = task_data['task_id']
    print(f"✅ 任务已提交，ID: {task_id}")

    # 2. 轮询状态
    while True:
        status_res = requests.get(f"{API_BASE}/status/{task_id}")
        status_data = status_res.json()
        print(f"⏳ 当前状态: {status_data['status']} | 进度: {status_data.get('progress', 'N/A')}%")
        
        if status_data['status'] == 'completed':
            print(f"🎉 渲染成功！视频地址: {API_BASE}{status_data['url']}")
            
            # 3. 标记为已发送（触发延迟删除）
            mark_res = requests.post(f"{API_BASE}/mark_as_sent/{task_id}")
            print(f"🧹 清理计划已设定: {mark_res.json()['message']}")
            break
        elif status_data['status'] == 'failed':
            print(f"❌ 渲染失败: {status_data.get('error')}")
            break
        
        time.sleep(2)

except Exception as e:
    print(f"💥 发生错误: {e}")