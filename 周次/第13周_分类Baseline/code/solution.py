"""第 13 周离线参考实现。"""

from ai_copilot_course.ml import accuracy, train_naive_bayes

def main():
    train = [("申请退款", "refund"), ("退货流程", "refund"), ("查询库存", "stock"), ("还有货吗", "stock")]
    test = [("退款多久到账", "refund"), ("库存多少", "stock")]
    model = train_naive_bayes(train)
    print({"accuracy": accuracy(model, test), "prediction": model.predict("我要退款")})

if __name__ == "__main__":
    main()
