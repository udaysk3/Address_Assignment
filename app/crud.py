from datetime import datetime
from typing import Iterable, List, Optional

from sqlmodel import Session, select

from .models import Address


def create_address(session: Session, address: Address) -> Address:
    session.add(address)
    session.commit()
    session.refresh(address)
    return address


def get_address(session: Session, address_id: int) -> Optional[Address]:
    return session.get(Address, address_id)


def list_addresses(session: Session) -> List[Address]:
    statement = select(Address).order_by(Address.created_at.desc())
    return list(session.exec(statement))


def update_address(session: Session, address: Address) -> Address:
    address.updated_at = datetime.utcnow()
    session.add(address)
    session.commit()
    session.refresh(address)
    return address


def delete_address(session: Session, address: Address) -> None:
    session.delete(address)
    session.commit()


