"""第25课练习起点：建立完整训练 manifest 与统一分类器接口。"""


def validate_dataset_and_splits(records, split_ids):
    # TODO: 拒绝重复 ID、跨 split 泄漏、遗漏 ID、空 split 与标签映射不一致。
    raise NotImplementedError("实现数据与切分审计")


def build_manifest(records, split_ids, *, model_config=None):
    # TODO: 绑定数据哈希、全部 split ID/哈希、标签、随机种子、模型/特征/代码/依赖与模型产物。
    raise NotImplementedError("实现可复现 manifest")


class ClassifierAdapter:
    def predict(self, text):
        # TODO: 统一输出 label/probabilities/confidence/model_version/threshold_version。
        raise NotImplementedError("实现分类器 adapter")


if __name__ == "__main__":
    print("TODO: 完成后运行 python3 solution.py 对照 expected_output.json")
