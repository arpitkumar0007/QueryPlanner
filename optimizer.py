import sys
import json
from parse import build_ra_tree, visualize_ra_tree
from pred_pushdown import pushdown_selections
from cost_estimator import estimate_cost
from join_optimization import join_optimize
import psycopg2


def get_db_connection():
    try:
        conn = psycopg2.connect(
            dbname="tpch", user="arpit", password="arpit123", host="localhost", port="5432"
        )
        return conn
    except Exception as e:
        print(f"Error connecting to the database: {e}", file=sys.stderr)
        raise


def fetch_table_statistics():
    conn = get_db_connection()
    cursor = conn.cursor()
    table_stats = {}
    try:
        cursor.execute("SELECT relname, n_live_tup FROM pg_stat_all_tables WHERE schemaname = 'public';")
        stats = cursor.fetchall()
        for stat in stats:
            table_name, row_count = stat
            table_stats[table_name] = row_count
    finally:
        cursor.close()
        conn.close()
    return table_stats



def main():
    command = sys.argv[1]
    sql_query = sys.argv[2] if len(sys.argv) > 2 else ''
    
    table_stats = fetch_table_statistics()

    if command == 'generate_tree':
        tree = build_ra_tree(sql_query)
        estimate_cost(tree, table_stats)
        dot_src = visualize_ra_tree(tree).source
        print(json.dumps({'dot_src': dot_src}))

    elif command == 'pushdown':
        tree = build_ra_tree(sql_query)
        tree = pushdown_selections(tree)
        estimate_cost(tree, table_stats)
        dot_src = visualize_ra_tree(tree).source
        print(json.dumps({'dot_src': dot_src}))
        
    elif command == 'joinopt':
        tree = build_ra_tree(sql_query)
        estimate_cost(tree, table_stats)
        tree = join_optimize(tree)
        estimate_cost(tree, table_stats)
        dot_src = visualize_ra_tree(tree).source
        print(json.dumps({'dot_src': dot_src}))

    elif command == 'cost':
        original_tree = build_ra_tree(sql_query)
        estimate_cost(original_tree, table_stats)

        optimized_tree = pushdown_selections(original_tree)
        estimate_cost(optimized_tree, table_stats)
        optimized_tree = join_optimize(optimized_tree)
        estimate_cost(optimized_tree, table_stats)

        comparison = {}
        if original_tree.cumulative_cost > (1.001 * optimized_tree.cumulative_cost):
            comparison['message'] = "The optimized tree has a lower cumulative cost!"
            comparison['class'] = "text-success"
        elif (original_tree.cumulative_cost * 1.001) < optimized_tree.cumulative_cost:
            comparison['message'] = "The optimized tree has a higher cumulative cost!"
            comparison['class'] = "text-danger"
        else:
            comparison['message'] = "Both trees have almost the same cumulative cost."
            comparison['class'] = "text-warning"


        print(json.dumps({
            'ra_tree_svg': visualize_ra_tree(original_tree).source,
            'current_tree_svg': visualize_ra_tree(optimized_tree).source,
            'ra_tree_cost': original_tree.cumulative_cost,
            'current_tree_cost': optimized_tree.cumulative_cost,
            'comparison_message': comparison['message'],
            'comparison_class': comparison['class']
        }))
    
    elif command == 'schema':
        conn = get_db_connection()
        cursor = conn.cursor()
        dot_lines = [
            "digraph Schema {",
            "rankdir=LR;", 
            "node [shape=box, style=filled, color=lightblue, fontname=Consolas];",  
            "edge [fontname=Consolas, color=gray];" 
        ]

        data_type_mapping = {
            "integer": "INT", "character varying": "VARCHAR", "character": "CHAR",
            "text": "TEXT", "boolean": "BOOL", "timestamp without time zone": "TIMESTAMP",
            "timestamp with time zone": "TIMESTAMPTZ", "numeric": "NUMERIC",
            "real": "REAL", "double precision": "DOUBLE", "date": "DATE"
        }
        
        dbname = conn.get_dsn_parameters()['dbname']
        
        try:
            cursor.execute("""
                SELECT table_name, column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'public'
                ORDER BY table_name, ordinal_position;
            """)
            columns_data = cursor.fetchall()

            tables = {}
            for table_name, column_name, data_type in columns_data:
                friendly_data_type = data_type_mapping.get(data_type, data_type.upper())
                if table_name not in tables:
                    tables[table_name] = []
                tables[table_name].append(f'{column_name} ({friendly_data_type})')

            for table_name, columns in tables.items():
                dot_lines.append(
                    f'{table_name} [label=<<B>{table_name.upper()}</B><BR ALIGN="LEFT" />' +
                    '<BR ALIGN="LEFT" />'.join(columns) +
                    '>, fillcolor=lightyellow];'
                )

            cursor.execute("""
                SELECT
                    tc.table_name AS source_table, kcu.column_name AS source_column,
                    ccu.table_name AS target_table, ccu.column_name AS target_column
                FROM information_schema.table_constraints AS tc
                JOIN information_schema.key_column_usage AS kcu
                    ON tc.constraint_name = kcu.constraint_name AND tc.table_schema = kcu.table_schema
                JOIN information_schema.constraint_column_usage AS ccu
                    ON ccu.constraint_name = tc.constraint_name AND ccu.table_schema = tc.table_schema
                WHERE tc.constraint_type = 'FOREIGN KEY';
            """)
            relationships = cursor.fetchall()

            for source_table, source_column, target_table, target_column in relationships:
                dot_lines.append(
                    f'{source_table} -> {target_table} [label="{source_column} -> {target_column}", color=blue];'
                )

        finally:
            cursor.close()
            conn.close()

        dot_lines.append("}")
        print(json.dumps({"dot": "\n".join(dot_lines), "dbname": dbname}))


if __name__ == '__main__':
    main()