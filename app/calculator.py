"""Restricted arithmetic tool: no eval(), execution or shell access."""
import ast
import math
import operator
import re

OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv}
def calculate(expression):
    expression=expression.replace("×","*").replace("÷","/").replace("＋","+").replace("－","-")
    if len(expression)>80 or not re.fullmatch(r"[0-9.()+*/\s-]+",expression):
        raise ValueError("只允許數字、四則運算符號和括號")
    tree=ast.parse(expression.strip(),mode="eval")
    def visit(node,depth=0):
        if depth>20: raise ValueError("計算式過深")
        if isinstance(node,ast.Constant) and type(node.value) in (int,float): result=node.value
        elif isinstance(node,ast.BinOp) and type(node.op) in OPS: result=OPS[type(node.op)](visit(node.left,depth+1),visit(node.right,depth+1))
        elif isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
            result=visit(node.operand,depth+1)*(-1 if isinstance(node.op,ast.USub) else 1)
        else: raise ValueError("不支援的運算")
        if abs(result)>10**12 or not math.isfinite(result): raise ValueError("數值超出範圍")
        return result
    return visit(tree.body)
