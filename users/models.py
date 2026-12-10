from sqlalchemy import String, create_engine, ForeignKey, Date, DateTime, func, JSON
from datetime import date, datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker, relationship
from random import shuffle

engine = create_engine("sqlite:///users.db", echo=False)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)

    username: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(nullable=True, unique=True)
    verifiedEmail: Mapped[bool] = mapped_column(nullable=False, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=func.now() 
    )

    joinedLeagues: Mapped[list["FantasyLeague"]] = relationship(back_populates="members")
    ownedLeagues: Mapped[list["FantasyLeague"]] = relationship(back_populates="owner")

class FantasyLeague(Base):
    __tablename__ = "fantasyleague"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    members: Mapped[list["User"]] = relationship(back_populates="joinedLeagues")
    owner: Mapped["User"] = relationship(back_populates="ownedLeagues")

    active: Mapped[bool] = mapped_column(nullable=False, default=True)
    joinable: Mapped[bool] = mapped_column(nullable=False, default=True)

    teams: Mapped[list["FantasyTeam"]] = relationship(back_populates="league")
    matches: Mapped[list["FantasyLeagueMatch"]] = relationship(back_populates="league")

    draftDate: Mapped[datetime] = mapped_column(nullable=True)
    draftOrder: Mapped[list["FantasyTeam"]] = relationship()

    def randomizeDraft(self):
        self.draftOrder = list(self.teams)
        shuffle(self.draftOrder)

    def checkDates(date:datetime):
        latestDraftTime = datetime(month=4, year=2026, day=15)
        if date > latestDraftTime:
            return False
        return True

    def createMatches(self, session, weeks=14):
        teams = list(self.teams)
        if len(teams) < 2 or weeks <= 0:
            return []

        rotation = teams + ([None] if len(teams) % 2 else [])
        rounds = []
        for i in range(len(rotation) - 1):
            pairings = []
            for index in range(len(rotation) // 2):
                first = rotation[index]
                second = rotation[-(index + 1)]
                if first is not None and second is not None:
                    pairings.append((first, second))
            rounds.append(pairings)
            rotation = [rotation[0], rotation[-1], *rotation[1:-1]]

        matches = []
        for week_index in range(weeks):
            for home_team, away_team in rounds[week_index % len(rounds)]:
                match = FantasyLeagueMatch(
                    league=self,
                    week=str(week_index + 1),
                    homeTeam=home_team,
                    awayTeam=away_team,
                    homeScore=0,
                    awayScore=0,
                )
                session.add(match)
                matches.append(match)
        return matches

class FantasyLeagueMatch(Base):
    __tablename__ = "fantasyleaguematch"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    league_id: Mapped[int] = mapped_column(ForeignKey("fantasyleague.id"), nullable=False)
    league: Mapped["FantasyLeague"] = relationship(back_populates="matches")

    week: Mapped[str] = mapped_column(nullable=False)

    homeTeam: Mapped["FantasyTeam"] = relationship(back_populates="homeMatches")
    awayTeam: Mapped["FantasyTeam"] = relationship(back_populates="awayMatches")

    homeScore: Mapped[int] = mapped_column(nullable=False)
    awayScore: Mapped[int] = mapped_column(nullable=False)


class FantasyTeam(Base):
    __tablename__ = "fantasyteam"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    user: Mapped["User"] = relationship(back_populates="fantasyTeams")
    league: Mapped["FantasyLeague"] = relationship(back_populates="teams")

    name: Mapped[str] = mapped_column(nullable=False)

    homeMatches: Mapped["FantasyLeagueMatch"] = relationship(back_populates="homeTeam")
    awayMatches: Mapped["FantasyLeagueMatch"] = relationship(back_populates="awayTeam")

    wins: Mapped[int] = mapped_column(nullable=False, default=0)
    ties: Mapped[int] = mapped_column(nullable=False, default=0)
    losses: Mapped[int] = mapped_column(nullable=False, default=0)

    active: Mapped[bool] = mapped_column(nullable=False, default=True)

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