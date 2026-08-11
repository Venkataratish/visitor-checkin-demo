"""Safe, fictional seed data makes the local demo useful immediately."""
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Business, Host, Visitor

def seed_database(db: Session) -> None:
    if not db.scalar(select(Host.id).limit(1)):
        db.add_all([
            Host(name="Jamieson Schmidt", email="jamieson.schmidt@example.com", department="Business"),
            Host(name="Alex Johnson", email="alex.johnson@example.com", department="Engineering"),
            Host(name="Sarah Williams", email="sarah.williams@example.com", department="Operations"),
            Host(name="Michael Brown", email="michael.brown@example.com", department="Sales"),
        ])
    if not db.scalar(select(Business.id).limit(1)):
        db.add_all([Business(name=n) for n in ["Business", "Engineering", "Operations", "Sales", "Facilities"]])
    if not db.scalar(select(Visitor.id).limit(1)):
        db.add_all([
            Visitor(full_name="John Smith", email="john.smith@example.com", phone="555-0101", company="Acme Corporation"),
            Visitor(full_name="Maya Patel", email="maya.patel@example.com", phone="555-0102", company="Northstar Labs"),
            Visitor(full_name="Elena Garcia", email="elena.garcia@example.com", phone="555-0103", company="Bluebird Studio"),
            Visitor(full_name="David Lee", email="david.lee@example.com", phone="555-0104", company="Summit Supply"),
            Visitor(full_name="Amina Yusuf", email="amina.yusuf@example.com", phone="555-0105", company="Brightline Group"),
        ])
    db.commit()

