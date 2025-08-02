import logging
from typing import TypedDict

from langgraph.constants import START, END
from langgraph.graph import StateGraph


# 定义输入状态的数据结构，使用TypedDict可以指定字典中每个键的类型
# 这里定义输入状态只包含一个字段：user_input（字符串类型）
class InputState(TypedDict):
    user_input: str


# 定义输出状态的数据结构
# 这里定义输出状态只包含一个字段：graph_output（字符串类型）
class OutputState(TypedDict):
    graph_output: str


# 定义整体状态的数据结构
# 包含了整个图中所有节点可能用到的所有字段
# foo: 中间处理结果
# user_input: 用户输入（来自InputState）
# graph_output: 图的输出（来自OutputState）
class OverallState(TypedDict):
    foo: str
    user_input: str
    graph_output: str


# 定义私有状态的数据结构
# 仅在特定节点之间传递的数据
# bar: 另一个中间处理结果
class PrivateState(TypedDict):
    bar: str


# 定义图的第一个节点函数
# 作用：接收用户输入，将其转换为包含foo字段的OverallState
# 参数：state - 输入状态，包含user_input字段
# 返回：包含foo字段的字典，值为用户输入加上" name"
def node_1(state: InputState) -> OverallState:
    # Write to OverallState
    return {"foo": state["user_input"] + " name"}


# 定义图的第二个节点函数
# 作用：读取上一个节点的结果，在其后添加"is"
# 参数：state - 整体状态，包含foo字段
# 返回：包含bar字段的字典，值为foo字段的值加上" is"
def node_2(state: OverallState) -> PrivateState:
    # Read from OverallState, write to PrivateState
    return {"bar": state["foo"] + " is"}


# 定义图的第三个节点函数
# 作用：读取上一个节点的结果，在其后添加"Lance"
# 参数：state - 私有状态，包含bar字段
# 返回：包含graph_output字段的字典，值为bar字段的值加上" Lance"
def node_3(state: PrivateState) -> OutputState:
    # Read from PrivateState, write to OutputState
    return {"graph_output": state["bar"] + " Lance"}


# 创建一个状态图构建器
# OverallState: 指定图中节点间传递的整体状态类型
# input_schema: 指定输入状态的类型为InputState
# output_schema: 指定输出状态的类型为OutputState
builder = StateGraph(OverallState, input_schema=InputState, output_schema=OutputState)

# 向图中添加节点
# 第一个参数是节点名称，第二个参数是处理该节点的函数
builder.add_node("node_1", node_1)
builder.add_node("node_2", node_2)
builder.add_node("node_3", node_3)

# 定义节点之间的连接关系（边）
# add_edge函数定义从一个节点到另一个节点的流向
builder.add_edge(START, "node_1")     # 从起始节点流向node_1
builder.add_edge("node_1", "node_2")  # 从node_1流向node_2
builder.add_edge("node_2", "node_3")  # 从node_2流向node_3
builder.add_edge("node_3", END)       # 从node_3流向结束节点

# 编译图，将其转换为可执行的对象
# compile()方法将定义好的图结构转换为可以调用的实际工作流
graph = builder.compile()

# 执行图处理流程
# invoke方法启动图的执行，传入初始输入状态
# 数据流转过程：
# 1. 输入 {"user_input": "My"} 到 node_1
# 2. node_1 处理后返回 {"foo": "My name"} 到 node_2
# 3. node_2 处理后返回 {"bar": "My name is"} 到 node_3
# 4. node_3 处理后返回最终结果 {"graph_output": "My name is Lance"}
var = graph.invoke({"user_input": "My"})

# 打印处理结果到控制台
print(var)
# 记录处理结果到日志
logging.info(var)
