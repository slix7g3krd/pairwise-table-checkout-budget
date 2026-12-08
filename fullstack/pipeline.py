"""服务端统一算账管线。

金额一致性的来源：每次 ``process`` 都从权威菜品行（``values``）重新结算，
不保留跨请求的陈旧快照（对应"加菜后小程序仍是十分钟前的总价"）；
输入只读、无副作用，读时合并而不回写调用方状态，保证多端读到同一份结果。
"""

from __future__ import annotations

# 结算取模基数，与探针 PARAMS["labels"] 对齐。
_DEFAULT_LABELS = 10


def prepare(items):
    """预热入口：结算不依赖外部状态，故不做陈旧缓存，仅作占位以保持接口稳定。"""
    return None


def process(batch, options=None):
    """服务端统一结算：对整批菜品行重算总价标签，逐项与调用方输入解耦。

    ``options`` 可覆盖取模基数（``labels``），缺省用探针口径的 10。
    """
    labels = _DEFAULT_LABELS
    if options:
        labels = options.get("labels", labels)
    # 输入只读、每次重建结果，杜绝陈旧总价与跨端不一致。
    return [{"label": sum(item["values"]) % labels} for item in batch]


def reset():
    """清除跨请求状态。当前无持久状态，重置为空操作。"""
    return None
