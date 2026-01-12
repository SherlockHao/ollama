from openai import OpenAI
import time
import json

# ================= 配置区域 =================
MODEL_NAME = "qwen2.5:7b"  # 确保你的模型名字和 ollama list 里的一致
# 使用 127.0.0.1 避免 Windows 下 localhost 的 IPv6 解析延迟
CLIENT = OpenAI(base_url='http://127.0.0.1:11434/v1', api_key='ollama')

test_sentences = [
    "你好啊",
    "我是你大哥",
    "现在呢",
    "是个小包工头",
    "除了你大哥呢",
    "你还有4个哥哥",
    "总共5个哥哥",
    "那我一天得赚多少钱",
    "才能养得起",
    "这一大家子啊"
]

def warm_up():
    """
    热启动函数：发送一个空请求，确保模型从硬盘加载到了显存中。
    """
    print(f"🔥 正在进行热启动 (加载模型 {MODEL_NAME} 到显存)...")
    start = time.time()
    try:
        CLIENT.chat.completions.create(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": "hi"}],
            max_tokens=1
        )
        print(f"✅ 热启动完成！加载耗时: {time.time() - start:.2f}s")
        print("-" * 60)
    except Exception as e:
        print(f"❌ 连接 Ollama 失败，请检查服务是否开启。错误信息: {e}")
        exit()

def run_batch_translation():
    # 1. 先执行热启动
    warm_up()

    print(f"{'ID':<4} | {'耗时 (秒)':<10} | {'原文':<15} | {'西班牙语译文'}")
    print("-" * 60)

    total_time = 0
    
    # 2. 批量执行
    for index, text in enumerate(test_sentences):
        
        loop_start = time.time()
        
        response = CLIENT.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system", 
                    "content": "将中文翻译成西班牙文. 语义尽量保证，但输出要极简、字数极少，以 JSON 格式输出，Key 为 'tr'."
                },
                {
                    "role": "user", 
                    "content": text
                }
            ],
            temperature=0,  # 0温度保证结果确定性
            response_format={"type": "json_object"}, # 强制JSON格式，杜绝废话
            stream=False # 这里的任务很短，非流式处理更方便统计完整时间
        )
        
        loop_end = time.time()
        elapsed = loop_end - loop_start
        total_time += elapsed

        # 解析结果
        try:
            content = response.choices[0].message.content
            json_content = json.loads(content)
            translation = json_content.get("tr", content)
        except:
            translation = content  # 解析失败则显示原始内容

        # 打印单行结果
        print(f"{index+1:<4} | {elapsed:<10.4f} | {text:<15} | {translation}")

    # 3. 统计
    avg_time = total_time / len(test_sentences)
    print("-" * 60)
    print(f"🚀 总计耗时: {total_time:.4f}s")
    print(f"⚡ 平均耗时: {avg_time:.4f}s / 条")

if __name__ == "__main__":
    run_batch_translation()