"""两种生成脚本共用的可选加测区。"""
CLIENT = "6c4e8ee2cf0af13ab38e4a18af7309f554b8e60e"

GROUPS = {
    "hw0": [("add", "加法与广播"), ("softmax_loss", "Softmax 损失"),
            ("softmax_regression_epoch", "SGD 原地更新")],
    "hw1": [("forward", "张量形状与轴"), ("topo_sort", "计算图拓扑排序"),
            ("compute_gradient", "反向传播与梯度累加")],
    "hw2": [("op_logsumexp", "LogSumExp 数值稳定性"), ("nn_flatten", "Flatten 保留批次维度"),
            ("transforms", "图像变换的边界参数")],
    "hw3": [("views", "视图与内存共享"), ("reductions", "CPU 归约"), ("matmul", "CPU 矩阵乘法")],
    "hw4": [("pad", "非对称零填充"), ("flip", "翻转与偏移量"), ("ptb", "词典与序列分批")],
}


def append_extra(doc, hw, site):
    def add(name, text, code=False):
        anchor = f"{hw}-{name}"
        cell = {"cell_type": "code" if code else "markdown", "metadata": {"id": anchor},
                "source": text.strip().splitlines(keepends=True)}
        if code:
            cell.update(execution_count=None, outputs=[])
        if doc["nbformat_minor"] >= 5:
            cell["id"] = anchor
        doc["cells"].append(cell)

    note = "请先按上文要求编译 CPU 后端。" if hw in ("hw3", "hw4") else ""
    add("extra", f"""## MoGrade 加测（可选）

以下是自编练习，独立记录进度，不影响原题成绩。沿用上面连接的 MoGrade 密钥，可任选一组运行。每组有 3 个检查点，在 Colab 用小样本计算，提交数值结果供服务器核对。无需 GPU。{note}

[查看加测成绩和提交记录]({site}?hw={hw}&track=extra)""")
    for i, (name, title) in enumerate(GROUPS[hw], 1):
        add(f"extra-{i}", f"# 第 {i} 组 · {title}\n!python3 -m mograde extra {hw} -k {name}", True)
    add("extra-status", f"# 只查询加测成绩\n!python3 -m mograde status {hw} --extra", True)
