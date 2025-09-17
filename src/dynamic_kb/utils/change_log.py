"""Change logging helper."""
from __future__ import annotations

from ..constants import SharedKey
from ..domain import ChangeRecord, SharedState

from .time import utc_now


def log_change(shared: SharedState, change: ChangeRecord) -> None:
    """Append a change record to the metadata layer."""
    metadata = shared.setdefault(SharedKey.METADATA.value, {})
    history = metadata.setdefault("change_history", [])
    record = {"timestamp": utc_now()}
    record.update(change)
    history.append(record)


if __name__ == "__main__":
    from ..shared_state import create_shared_state

    store = create_shared_state("renewable energy")
    log_change(store, {"action": "create", "actor": "system"})
    print(store[SharedKey.METADATA.value]["change_history"])
