import uuid
import random
from collections import deque
from datetime import datetime, timedelta
from typing import Callable
from helper import Helper

from faker import Faker

fake = Faker()

helper = Helper()


class DataProcessor:
    # ---------------------------------------------------------------------------
    # Primitive value generators
    # ---------------------------------------------------------------------------

    def random_ts(self, start_days_ago: int = 730) -> str:
        delta = timedelta(
            days=random.randint(0, start_days_ago),
            seconds=random.randint(0, 86_400),
        )
        return (datetime.now() - delta).strftime("%Y-%m-%d %H:%M:%S")


    def random_date(self, start_days_ago: int = 730) -> str:
        delta = timedelta(days=random.randint(0, start_days_ago))
        return (datetime.now() - delta).strftime("%Y-%m-%d")


    def truncate(self, value: str, max_len: int | None) -> str:
        """Clip a string to max_len, if a length limit applies."""
        if max_len is not None and len(value) > max_len:
            return value[:max_len]
        return value


    # ---------------------------------------------------------------------------
    # Column-name-aware generators
    # ---------------------------------------------------------------------------

    def phone_number(self, max_len: int | None) -> str:
        digits = max_len if max_len else 10
        digits = max(7, min(digits, 15))  # same phone-number bounds
        return "".join(random.choices("0123456789", k=digits))
    
    def parse_type(self, col_type: str) -> tuple[str, int | None]:
        """
        Split a SQL type string into (base_type, max_length).
        'varchar(10)' -> ('varchar', 10)
        'text'        -> ('text', None)
        """
        col_type = col_type.lower().strip()

        if "(" in col_type:
            base, rest = col_type.split("(", 1)
            digits = rest.split(")")[0].strip()
            try:
                return base.strip(), int(digits.split(",")[0])
            except (ValueError, IndexError):
                return base.strip(), None

        return col_type, None
    
    def generate_string(self, column_name, max_len=None):
        if column_name.lower().endswith("_key"):
            value = fake.unique.uuid4()
        else:
            value = fake.word()

        return self.truncate(value, max_len)
    

dataProcessor = DataProcessor()




NAME_GENERATORS: list[tuple[str, Callable]] = [
    ("email",        lambda: fake.email()),
    ("phone",        lambda max_len=None: dataProcessor.phone_number(max_len)),
    ("first_name",   lambda: fake.first_name()),
    ("last_name",    lambda: fake.last_name()),
    ("full_name",    lambda: fake.name()),
    ("name",         lambda: fake.name()),
    ("address",      lambda: fake.address().replace("\n", ", ")),
    ("city",         lambda: fake.city()),
    ("state",        lambda: fake.state()),
    ("country",      lambda: fake.country()),
    ("zip",          lambda: fake.postcode()),
    ("postal",       lambda: fake.postcode()),
    ("url",          lambda: fake.url()),
    ("website",      lambda: fake.url()),
    ("ip_address",   lambda: fake.ipv4()),
    ("username",     lambda: fake.user_name()),
    ("company",      lambda: fake.company()),
    ("title",        lambda: fake.sentence(nb_words=4).rstrip(".")),
    ("description",  lambda: fake.sentence()),
    ("notes",        lambda: fake.sentence()),
    ("color",        lambda: fake.color_name()),
    ("currency",     lambda: random.choice(["USD", "EUR", "GBP", "INR", "JPY"])),
    ("code",         lambda: fake.bothify(text="??-####").upper()),
]


TYPE_GENERATORS = {
    "string": lambda column_name=None, max_len=None: dataProcessor.generate_string(column_name, max_len),
    "varchar": lambda column_name=None, max_len=None: dataProcessor.generate_string(column_name, max_len),
    "char": lambda column_name=None, max_len=None: dataProcessor.generate_string(column_name, max_len),
    "text": lambda column_name=None, max_len=None: fake.sentence(),
    "boolean": lambda column_name=None, max_len=None: random.choice([True, False]),
    "int": lambda column_name=None, max_len=None: random.randint(1,1000),
    "integer": lambda column_name=None, max_len=None: random.randint(1,1000),
    "bigint": lambda column_name=None, max_len=None: random.randint(1,1000000),
    "tinyint": lambda column_name=None, max_len=None: random.randint(1,10),
    "smallint": lambda column_name=None, max_len=None: random.randint(1,100),
    "decimal": lambda column_name=None, max_len=None: round(random.uniform(0.1,100),4),
    "float": lambda column_name=None, max_len=None: round(random.uniform(0,1),6),
    "numeric": lambda column_name=None, max_len=None: round(random.uniform(0.1,100),4),
    "date": lambda column_name=None, max_len=None: dataProcessor.random_date(),
    "timestamp": lambda column_name=None, max_len=None: dataProcessor.random_ts(),
    "datetime": lambda column_name=None, max_len=None: dataProcessor.random_ts(),
    "json": lambda column_name=None, max_len=None:'{"key":"value"}',
    "jsonb": lambda column_name=None, max_len=None:'{"key":"value"}',
    "uuid": lambda column_name=None, max_len=None:str(uuid.uuid4()),
}


class Ordering:
    # ---------------------------------------------------------------------------
    # Row count decision  (fully generic)
    # ---------------------------------------------------------------------------

    def decide_row_count(
        self,
        table_name: str,
        table: dict,
        fk_map: dict,
        root_tables: set[str],
        generated: dict[str, list],
        root_row_count: int,
        rows_per_root: int,
        lookup_size: int,
    ) -> int:
        """
        Decide how many rows to generate for a table — with zero hardcoding.

        Priority order
        --------------
        1. UNIQUE FK column present
        → one-to-one with that parent → return len(parent rows)

        2. Lookup table (no FKs)
        → return lookup_size  (small stable reference data)

        3. Directly references a root table
        → return root_row_count × rows_per_root

        4. Ancestor chain reaches a root table
        → scale by the largest directly-referenced parent pool

        5. Fallback
        → largest parent pool size, minimum lookup_size
        """
        unique_cols = helper.get_unique_cols(table)
        fk_cols = fk_map.get(table_name, {})

        # ── Rule 1: UNIQUE FK → one-to-one ──────────────────────────────────────
        for col_name in unique_cols:
            if col_name in fk_cols:
                parent = fk_cols[col_name]["references_table"]
                parent_rows = generated.get(parent, [])
                if parent_rows:
                    return len(parent_rows)

        # ── Rule 2: Lookup / config table ───────────────────────────────────────
        if helper.is_lookup_table(table_name, fk_map):
            return lookup_size

        # ── Rule 3: Direct FK to a root table ───────────────────────────────────
        for fk_info in fk_cols.values():
            if fk_info["references_table"] in root_tables:
                return root_row_count * rows_per_root

        # ── Rule 4: Ancestor chain reaches root ─────────────────────────────────
        if helper.ancestors_include_root(table_name, fk_map, root_tables):
            parent_sizes = [
                len(generated.get(fk_info["references_table"], []))
                for fk_info in fk_cols.values()
            ]
            if parent_sizes:
                return max(parent_sizes)

        # ── Rule 5: Fallback ─────────────────────────────────────────────────────
        parent_sizes = [
            len(generated.get(fk_info["references_table"], []))
            for fk_info in fk_cols.values()
            if generated.get(fk_info["references_table"])
        ]
        return max(parent_sizes) if parent_sizes else lookup_size



    # ---------------------------------------------------------------------------
    # Topological sort  (Kahn's algorithm)
    # ---------------------------------------------------------------------------

    def topo_sort(
        self,
        tables_by_name: dict[str, dict],
        fk_map: dict[str, dict],
    ) -> list[str]:
        """Return table names in FK-dependency order (parents before children)."""
        in_degree: dict[str, int]       = {t: 0 for t in tables_by_name}
        adj:       dict[str, list[str]] = {t: [] for t in tables_by_name}

        for table_name, fks in fk_map.items():
            for fk_info in fks.values():
                parent = fk_info["references_table"]
                if parent in tables_by_name and parent != table_name:
                    adj[parent].append(table_name)
                    in_degree[table_name] += 1

        queue = deque(t for t, deg in in_degree.items() if deg == 0)
        order: list[str] = []

        while queue:
            node = queue.popleft()
            order.append(node)
            for child in adj[node]:
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    queue.append(child)

        # Append any tables caught in cycles
        order.extend(t for t in tables_by_name if t not in order)
        return order
    

ordering = Ordering()


class Generator:
    # ---------------------------------------------------------------------------
    # Main generator
    # ---------------------------------------------------------------------------

    def generate_all_tables(
        self,
        db_structure: dict,
        root_row_count: int = 10,
        rows_per_root: int = 5,
        lookup_size: int = 10,
    ) -> dict[str, list[dict]]:
        """
        Generate fake rows for every table in *table*, in FK-dependency order.

        Parameters
        ----------
        database          : any JSON database file
        root_row_count  : rows for root tables (no FKs) e.g. number of users
        rows_per_root   : multiplier for tables that scale with root rows
                        e.g. orders-per-customer, sessions-per-user
        lookup_size     : rows for lookup/config tables (no FKs, purely referenced)

        Returns
        -------
        { table_name: [row_dict, ...] }  in correct insertion order
        """
        for table in db_structure["tables"]:
            if "columns" not in table or not table["columns"]:
                raise ValueError(f"Table {table['table_name']} has no columns defined.")

            fk_map         = helper.build_fk_map(db_structure)
            tables_by_name = {t["table_name"]: t for t in db_structure["tables"]}
            root_tables    = helper.find_root_tables(fk_map)
            order          = ordering.topo_sort(tables_by_name, fk_map)

            print(f"  Root tables detected: {sorted(root_tables)}")

            generated: dict[str, list[dict]] = {}

            for table_name in order:
                table       = tables_by_name[table_name]
                unique_cols = helper.get_unique_cols(table)
                null_cols   = helper.get_null_cols(table)
                fk_cols     = fk_map.get(table_name, {})
                pk_col      = helper.get_pk_col(table)
                print(f"Root table {root_tables}")

                # Special case: root tables always use root_row_count
                if table_name in root_tables:
                    n_rows = root_row_count
                else:
                    n_rows = ordering.decide_row_count(
                        table_name, table, fk_map, root_tables,
                        generated, root_row_count, rows_per_root, lookup_size,
                    )
                
                rows = self.generate_rows(
                    table=table,
                    n_rows=n_rows,
                    pk_col=pk_col,
                    null_col=null_cols,
                    unique_cols=unique_cols,
                    fk_cols=fk_cols,
                    generated=generated,
                )

                generated[table_name] = rows
                print(f"  ✓ {table_name:<50} {len(rows):>6} rows")

        return generated
    
    def generate_by_column_name(self, col_name: str, max_len: int | None) -> str | None:
        """
        Look for a recognizable pattern in the column name and return a
        sensible fake value for it. Returns None if no pattern matches,
        so the caller falls back to the generic type-based generator.
        """
        lowered = col_name.lower()

        for keyword, generator in NAME_GENERATORS:
            if keyword in lowered:
                try:
                    value = generator(max_len) if keyword == "phone" else generator()
                except TypeError:
                    value = generator()
                return dataProcessor.truncate(str(value), max_len)

        return None


    # ---------------------------------------------------------------------------
    # Row builder
    # ---------------------------------------------------------------------------

    def generate_rows(
        self,
        table: dict,
        n_rows: int,
        pk_col: str | None,
        null_col: set[str] | None,
        unique_cols: set[str],
        fk_cols: dict,
        generated: dict[str, list],
    ) -> list[dict]:
        """
        Build n_rows row dicts for one table, honouring all constraints.

        Column priority (first matching rule wins):
        1. Primary key        → fresh UUID
        2. UNIQUE FK          → one-to-one pool (shuffled parent IDs, no reuse)
        3. Normal FK          → random.choice from parent pool
        4. UNIQUE non-FK      → pre-generated deduplicated value pool
        5. Regular column     → random value for its type
        """
        # ── Pre-build one-to-one pools for UNIQUE FK columns ────────────────────
        one_to_one_pools: dict[str, list] = {}
        for col_name in unique_cols:
            if col_name in fk_cols:
                parent_table = fk_cols[col_name]["references_table"]
                parent_col   = fk_cols[col_name]["references_column"]
                parent_rows  = generated.get(parent_table, [])
                pool = [r[parent_col] for r in parent_rows]
                random.shuffle(pool)
                n_rows = min(n_rows, len(pool))   # can't exceed parent size
                one_to_one_pools[col_name] = pool

        # ── Pre-build unique value pools for non-FK unique columns ──────────────
        unique_value_pools: dict[str, list] = {}
        for col_name in unique_cols:
            if col_name not in fk_cols:
                col_def = next(c for c in table["columns"] if c["name"] == col_name)
                # Generate a larger set then deduplicate
                pool = list({
                    self.generate_value(col_def["type"], col_name)
                    for _ in range(n_rows)
                })
                unique_value_pools[col_name] = pool[:n_rows]

        # ── Generate rows ────────────────────────────────────────────────────────
        rows: list[dict] = []
        for i in range(n_rows):
            row: dict = {}

            for col in table["columns"]:
                col_name = col["name"]
                col_type = col["type"]

                if col.get("primary_key"):
                    row[col_name] = str(uuid.uuid4())

                elif col_name in one_to_one_pools:
                    row[col_name] = one_to_one_pools[col_name][i]

                elif col_name in fk_cols:
                    parent_table = fk_cols[col_name]["references_table"]
                    parent_col   = fk_cols[col_name]["references_column"]
                    parent_rows  = generated.get(parent_table, [])
                    row[col_name] = random.choice(parent_rows)[parent_col] if parent_rows else None

                elif col_name in unique_value_pools:
                    pool = unique_value_pools[col_name]
                    row[col_name] = pool[i] if i < len(pool) else str(uuid.uuid4())

                else:
                    row[col_name] = self.generate_value(col_type, col_name)

            rows.append(row)

        return rows


    def generate_value(self, col_type: str, col_name: str = "") -> object:
        """
        Return a single fake value for the given SQL type and column name.

        1. Try a column-name-aware generator (e.g. phone_number → digits).
        2. Fall back to the generic type-based generator.
        3. Always respect a varchar(N)/char(N) length limit if present.
        """
        base_type, max_len = dataProcessor.parse_type(col_type)

        # Column-name-aware generation (only meaningful for string-like types)
        if base_type in ("string", "varchar", "char", "text") and col_name:
            smart_value = self.generate_by_column_name(col_name, max_len)
            if smart_value is not None:
                return smart_value

        gen = TYPE_GENERATORS.get(base_type)
        if gen:
            value = gen(
                column_name=col_name,
                max_len=max_len
            )

            if isinstance(value, str):
                return dataProcessor.truncate(value, max_len)

            return value

        # Unknown type fallback
        return dataProcessor.truncate(str(uuid.uuid4()), max_len)



