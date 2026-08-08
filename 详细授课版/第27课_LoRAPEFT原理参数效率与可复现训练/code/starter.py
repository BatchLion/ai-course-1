"""第27课练习起点：LoRA 数学与可验证 PEFT manifest。"""


def lora_forward(base, a, b, vector, alpha):
    # TODO: 验证矩阵形状，实现 W x + (alpha/r) B A x，且不得修改 base。
    raise NotImplementedError("实现 LoRA 前向")


def adapter_manifest(config, *, dataset_sha256, split_ids_sha256, checkpoint):
    # TODO: 绑定 base/tokenizer 修订、库版本、标签/模板、训练参数、数据/切分与 checkpoint 哈希。
    raise NotImplementedError("实现完整 adapter manifest")


def load_adapter(manifest, runtime, checkpoint):
    # TODO: 加载前逐字段兼容校验并从 checkpoint 内容重算 SHA-256。
    raise NotImplementedError("实现兼容性加载")


if __name__ == "__main__":
    print("TODO: 完成后运行 python3 solution.py 对照 expected_output.json")
