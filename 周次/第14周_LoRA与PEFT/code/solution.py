"""第 14 周离线参考实现。"""

from ai_copilot_course.ml import LowRankLinear

def main():
    layer = LowRankLinear([[1.0, 0.0], [0.0, 1.0]], rank=1)
    before = layer.forward([1.0, 0.0])
    losses = [layer.train_step([1.0, 0.0], [0.0, 1.0], 0.2) for _ in range(60)]
    print({"before": before, "after": layer.forward([1.0, 0.0]), "loss": losses[-1], "base_frozen": layer.base})

if __name__ == "__main__":
    main()
