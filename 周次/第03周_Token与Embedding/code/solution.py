"""第 03 周离线参考实现。"""

from ai_copilot_course.retrieval import cosine, hashed_embedding, tokens

def main():
    a, b = "退款多久到账", "退款通常1至3个工作日到账"
    print({"tokens": tokens(a), "similarity": round(cosine(hashed_embedding(a), hashed_embedding(b)), 4)})

if __name__ == "__main__":
    main()
