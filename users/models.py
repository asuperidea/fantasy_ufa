from sqlalchemy import String, create_engine, ForeignKey, Date, DateTime, func, Boolean, JSON
from datetime import date, datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, relationship

engine = create_engine("sqlite:///database.db", echo=False)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass

class User(Base):
    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)

    username = Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(nullable=True, unique=True)
    verifiedEmail: Mapped[Boolean] = mapped_column(nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=func.now() 
    )

    joinedLeagues: Mapped[list["FantasyLeague"]] = relationship(back_populates="members")
    ownedLeagues: Mapped[list["FantasyLeague"]] = relationship(back_populates="owner")

class FantasyLeague(Base):
    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    members: Mapped[list["User"]] = relationship(back_populates="joinedLeagues")
    owner: Mapped["User"] = relationship(back_populates="ownedLeagues")

    teams: Mapped


class FantasyTeam(Base):
    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    user: Mapped["User"] = relationship(back_populates="fantasyTeams")

    name: Mapped[str] = mapped_column(nullable=False)

    totalPlayers: Mapped[list[str] | None] = mapped_column(
        JSON,
        nullable=True,
        info={"max_length": 10},
    )

    startingPlayers: Mapped[list[str] | None] = mapped_column(
        JSON,
        nullable=True,
        info={"max_length": 7},
    )

    reservePlayers: Mapped[list[str] | None] = mapped_column(
        JSON,
        nullable=True,
        info={"max_length": 3},
    )

def init_db():
    Base.metadata.create_all(engine)