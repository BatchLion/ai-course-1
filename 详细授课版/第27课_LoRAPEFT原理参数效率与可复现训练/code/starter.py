"""第27课练习起点：实现 LoRA 的低秩增量前向（教学 toy）。"""


def matvec(matrix: list[list[float]], vector: list[float]) -> list[float]:
    # TODO: 先校验形状，再计算矩阵向量乘。
    raise NotImplementedError


def lora_forward(base: list[list[float]], a: list[list[float]], b: list[list[float]], vector: list[float], alpha: float) -> list[float]:
    # TODO: W x + (alpha / rank) B A x；不得修改 W。
    raise NotImplementedError


def adapter_manifest(config: dict[str, object], dataset_hash: str) -> dict[str, object]:
    # TODO: 绑定 base revision、LoRA 配置、模板、数据哈希与 seed。
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit("本文件只演示低秩机制，不代表已训练真实语言模型")
