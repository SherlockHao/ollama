from openai import OpenAI
import time

# 1. 强制使用 IPv4 地址，避免 Windows DNS 解析延迟
client = OpenAI(
    base_url='http://127.0.0.1:11434/v1',
    api_key='ollama',
)

print("正在发送请求...")
start_time = time.time()

# 2. 开启流式输出 (stream=True) 以监测首字延迟
response = client.chat.completions.create(
    model="qwen3:4b",
    messages=[
        {"role": "system", "content": "你是一个翻译API。直接输出JSON，不要包含markdown代码块或任何解释。"},
        {"role": "user", "content": "把‘没什么问题’翻译成西班牙语，Key为tr"}
    ],
    # 3. 强制 JSON 模式（Ollama 新版特性），防止模型生成多余废话
    response_format={"type": "json_object"}, 
    stream=True 
)

# 计算首字时间（Time to First Token）
first_token_received = False
full_content = ""

for chunk in response:
    if not first_token_received:
        first_time = time.time() - start_time
        print(f"⚡ 首字生成耗时 (TTFT): {first_time:.4f}s")
        first_token_received = True
    
    content = chunk.choices[0].delta.content
    if content:
        full_content += content
        # print(content, end="", flush=True) # 如果想看实时打印可取消注释

total_time = time.time() - start_time
print(f"\n✅ 总耗时: {total_time:.4f}s")
print(f"📄 最终结果: {full_content}")