import sqlglot
from sqlglot import expressions as exp
from graphviz import Digraph
import uuid


COLOR_MAP = {
    'Relation': '#AED6F1',    
    'Selection': '#F9E79F',   
    'Projection': '#ABEBC6',  
    'Join': '#F5B7B1',        
    'Subquery': '#D7BDE2',    
}

class RANode:
    def to_dot(self, dot=None, parent_id=None):
        if dot is None:
            dot = Digraph()
            dot.attr(rankdir='BT')  # Bottom-to-top layout(ulta arrow)

        node_id = str(uuid.uuid4()) #unique id to the node
        node_type = self.__class__.__name__
        fillcolor = COLOR_MAP.get(node_type, '#ffffff')

        dot.node(
            node_id,
            self._dot_label(),
            shape='box',
            style='rounded,filled',
            fillcolor=fillcolor,
            fontname='Helvetica'
        )

        if parent_id is not None: # making the edge here if parent exists
            dot.edge(node_id, parent_id)


        # Recursively process children (child,left,right)
        if hasattr(self, 'child'):
            self.child.to_dot(dot, node_id)
        if hasattr(self, 'left'):
            self.left.to_dot(dot, node_id)
        if hasattr(self, 'right'):
            self.right.to_dot(dot, node_id)

        return dot


    def get_alias(self):
        pass

    def __repr__(self):
        return self.__str__()




class Relation(RANode):
    def __init__(self, table_name, alias=None):
        self.table_name = table_name
        self.alias = alias


    def _dot_label(self): # formats the text that is to appear inside the node
        label = f"Table: {self.table_name}"
        if self.alias:
            label += f" AS {self.alias}"
        if hasattr(self, 'cost'):
            label += f"\nCost: {self.cost:.2e}"
        if hasattr(self, 'cumulative_cost'):
            label += f"\nCumulative Cost: {self.cumulative_cost:.2e}"
        return label


    def get_alias(self):
        return self.alias if self.alias else self.table_name


    def __str__(self):
        if self.alias:
            return f'Relation("{self.table_name} AS {self.alias}")'
        return f'Relation("{self.table_name}")'




class Selection(RANode):
    def __init__(self, condition, child):
        self.condition = condition
        self.child = child

    def _dot_label(self): # formats the text that is to appear inside the node
        cond = self.condition if len(self.condition) <= 50 else self.condition[:50] + '...'
        label = f"σ\n{cond}"
        if hasattr(self, 'cost'):
            label += f"\nCost: {self.cost:.2e}"
        if hasattr(self, 'cumulative_cost'):
            label += f"\nCumulative Cost: {self.cumulative_cost:.2e}"
        return label


    def get_alias(self):
        return self.child.get_alias()


    def __str__(self):
        return f'Selection("{self.condition}", {self.child})'




class Projection(RANode):
    def __init__(self, columns, child):
        self.columns = columns
        self.child = child


    def _dot_label(self): # formats the text that is to appear inside the node
        cols = '\n'.join([f'• {col}' for col in self.columns[:3]])
        if len(self.columns) > 3:
            cols += '\n...'
        label = f"π\n{cols}"
        if hasattr(self, 'cost'):
            label += f"\nCost: {self.cost:.2e}"
        if hasattr(self, 'cumulative_cost'):
            label += f"\nCumulative Cost: {self.cumulative_cost:.2e}"
        return label


    def get_alias(self):
        return self.child.get_alias()


    def __str__(self):
        return f"Projection({self.columns}, {self.child})"



class Join(RANode):
    def __init__(self, left, right, condition):
        self.left = left
        self.right = right
        self.condition = condition

    def _dot_label(self): # formats the text that is to appear inside the node
        cond = self.condition if len(self.condition) <= 50 else self.condition[:50] + '...'
        label = f"Join({cond})"
        if hasattr(self, 'cost'):
            label += f"\nCost: {self.cost:.2e}"
        if hasattr(self, 'cumulative_cost'):
            label += f"\nCumulative Cost: {self.cumulative_cost:.2e}"
        return label

    def __str__(self):
        return f'Join({self.left}, {self.right}, "{self.condition}")'




class Subquery(RANode):
    def __init__(self, alias, child):
        self.alias = alias
        self.child = child


    def _dot_label(self): # formats the text that is to appear inside the node
        label = f"Subquery: {self.alias or ''}"
        if hasattr(self, 'cost'):
            label += f"\nCost: {self.cost:.2e}"
        if hasattr(self, 'cumulative_cost'):
            label += f"\nCumulative Cost: {self.cumulative_cost:.2e}"
        return label


    def get_alias(self):
        return self.alias if self.alias else self.child.get_alias()


    def __str__(self):
        return f'Subquery("{self.alias}", {self.child})'





# Helper function to build a Relation or Subquery node from a table, alias, or subquery node
def build_table(node):

    # Direct table reference, preserve alias if present
    if isinstance(node, exp.Table):
        table_name = node.this.name
        alias_name = node.alias if node.alias else None
        return Relation(table_name, alias_name)


    # Alias table or subquery
    if isinstance(node, exp.Alias):
        child = node.this
        alias_name = node.alias
        # table alias
        if isinstance(child, exp.Table):
            return Relation(child.name, alias_name)
        # Subquery alias
        if isinstance(child, exp.Subquery):
            sub_sql = child.this.sql()
            sub_ra = build_ra_tree(sub_sql)
            return Subquery(alias_name, sub_ra)


    # Inline subquery without explicit Alias (very rare)
    if isinstance(node, exp.Subquery):
        alias_expr = node.args.get("alias")
        alias_name = alias_expr.name if alias_expr else None
        sub_sql = node.this.sql()
        sub_ra = build_ra_tree(sub_sql)
        return Subquery(alias_name, sub_ra)

    raise ValueError(f"Unhandled node type in FROM clause: {node}")





# Main function to construct the RA tree from a SQL query
def build_ra_tree(query):

    ast = sqlglot.parse_one(query)
    from_expr = ast.args.get("from")
    if not from_expr:
        raise ValueError("No FROM clause found in query")


    # Build base relation or subquery
    ra_node = build_table(from_expr.this)


    # Process JOINs
    for join in ast.args.get("joins", []):
        right = build_table(join.this)
        condition = join.args.get("on").sql() if join.args.get("on") else "TRUE"
        ra_node = Join(ra_node, right, condition)


    # Apply WHERE and then SELECT
    if where := ast.args.get("where"):
        ra_node = Selection(where.sql(), ra_node)
    if select := ast.args.get("expressions"):
        ra_node = Projection([expr.sql() for expr in select], ra_node)

    return ra_node





#generate the visual represenetation of RA TREE.
def visualize_ra_tree(ra_root, format='png', view=False):
    try:
        dot = ra_root.to_dot()
        dot.format = format
        if view:
            dot.view(cleanup=True)
        return dot
    except ImportError:
        raise RuntimeError("Please install graphviz: pip install graphviz")