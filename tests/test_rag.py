from app.services.rag_service import retrieve_relevant_chunks

queries = [
    "Apache Tomcat 9.0.x 常见风险点",
    "Log4Shell 怎么修复",
    "RocketMQ 敏感信息泄露"
]

for q in queries:
    print(f"\n==== 查询: {q} ====")
    results = retrieve_relevant_chunks(q)

    if not results:
        print("未检索到足够相关的知识片段")
        continue

    for item in results:
        print(f"[{item['score']:.4f}] {item['source']} -> {item['text'][:100]}")