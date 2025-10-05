from parse import RANode, Relation, Selection, Projection, Join, Subquery
from graphviz import Digraph
from pred_pushdown import extract_columns



def estimate_cost(node: RANode, table_stats: dict):
    if isinstance(node, Relation):
        table_name = node.table_name.lower()
        row_count = table_stats.get(table_name, 0)
        node.cost = row_count
        node.cumulative_cost = row_count 
        return row_count

    elif isinstance(node, Selection):
        child_cost = estimate_cost(node.child, table_stats)
        filtered_count = child_cost * 0.1
        node.cost = max(10, filtered_count)
        node.cumulative_cost = node.cost + node.child.cumulative_cost
        return node.cost

    elif isinstance(node, Projection):
        child_cost = estimate_cost(node.child, table_stats)
        node.cost = child_cost
        node.cumulative_cost = node.cost + node.child.cumulative_cost
        return node.cost

    elif isinstance(node, Join):
        left_cost = estimate_cost(node.left, table_stats)
        right_cost = estimate_cost(node.right, table_stats)
        join_count = left_cost * right_cost * 0.01
        node.cost = max(50, join_count)
        node.cumulative_cost = node.cost + node.left.cumulative_cost + node.right.cumulative_cost
        return node.cost

    elif isinstance(node, Subquery):
        child_cost = estimate_cost(node.child, table_stats)
        node.cost = child_cost
        node.cumulative_cost = node.cost + node.child.cumulative_cost
        return node.cost

    else: 
        node.cost = 10
        node.cumulative_cost = 50
        return 10





def visualize_costs(ra_tree: RANode):
    dot = Digraph()

    def add_node(dot, node):
        if isinstance(node, Relation):
            label = f"Relation: {node.table_name}\nCost: {node.cost}\nCumulative Cost: {node.cumulative_cost}"
        elif isinstance(node, Selection):
            label = f"Selection: {node.condition}\nCost: {node.cost}\nCumulative Cost: {node.cumulative_cost}"
        elif isinstance(node, Projection):
            label = f"Projection: {', '.join(node.columns)}\nCost: {node.cost}\nCumulative Cost: {node.cumulative_cost}"
        elif isinstance(node, Join):
            label = f"Join: {node.condition}\nCost: {node.cost}\nCumulative Cost: {node.cumulative_cost}"
        elif isinstance(node, Subquery):
            label = f"Subquery: {node.alias}\nCost: {node.cost}\nCumulative Cost: {node.cumulative_cost}"
        else:
            label = f"Unknown Node\nCost: {node.cost}\nCumulative Cost: {node.cumulative_cost}"

        node_id = str(id(node))
        dot.node(node_id, label)


        if hasattr(node, 'child') and node.child:
            child_id = str(id(node.child))
            add_node(dot, node.child)
            dot.edge(node_id, child_id)

        if hasattr(node, 'left') and node.left:
            left_id = str(id(node.left))
            add_node(dot, node.left)
            dot.edge(node_id, left_id)

        if hasattr(node, 'right') and node.right:
            right_id = str(id(node.right))
            add_node(dot, node.right)
            dot.edge(node_id, right_id)



    add_node(dot, ra_tree)
    dot = ra_tree.to_dot()  
    dot.format = 'png'
    return dot