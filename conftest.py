"""测试前置：使用临时数据目录，强制 mock 模式，避免污染真实数据。"""

import os
import tempfile

_tmp = tempfile.mkdtemp(prefix="support-test-")
os.environ["DATA_DIR"] = _tmp
os.environ["TICKET_DB_PATH"] = os.path.join(_tmp, "test.db")
os.environ["KB_PATH"] = os.path.join(_tmp, "knowledge_base.json")
os.environ["AGENT_MODE"] = "mock"
