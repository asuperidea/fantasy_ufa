from sqlalchemy import String, create_engine, ForeignKey, Date, DateTime, func, JSON, UniqueConstraint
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

    hash: Mapped[str] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=func.now() 
    )

    joinedLeagues: Mapped[list["FantasyLeague"]] = relationship(back_populates="members", secondary="league_member_association")
    ownedLeagues: Mapped[list["FantasyLeague"]] = relationship(back_populates="owner")
    fantasyTeams: Mapped[list["FantasyTeam"]] = relationship(back_populates="user")

class FantasyLeague(Base):
    __tablename__ = "fantasyleague"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    members: Mapped[list["User"]] = relationship(
        secondary="league_member_association",
        back_populates="joinedLeagues",
    )
    owner: Mapped["User"] = relationship(back_populates="ownedLeagues")
    owner_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)

    active: Mapped[bool] = mapped_column(nullable=False, default=True)
    joinable: Mapped[bool] = mapped_column(nullable=False, default=True)

    teams: Mapped[list["FantasyTeam"]] = relationship(back_populates="league", cascade="all, delete-orphan",)
    matches: Mapped[list["FantasyLeagueMatch"]] = relationship(back_populates="league")

    draftDate: Mapped[datetime] = mapped_column(nullable=True)
    draftSlots: Mapped[list["DraftSlot"]] = relationship(
        back_populates="league",
        order_by="DraftSlot.position",
        cascade="all, delete-orphan",
    )
    draftActive: Mapped[bool] = mapped_column(nullable=False, default=False)
    draftHistory: Mapped[list["DraftPick"]] = mapped_column(back_populates="league")
    @property
    def draftOrder(self) -> list["FantasyTeam"]:
        return [slot.team for slot in self.draftSlots]

    def randomizeDraft(self, session):
        shuffled_teams = list(self.teams)
        shuffle(shuffled_teams)

        # Clear existing slots before inserting new positions
        self.draftSlots.clear()
        session.flush()

        for index, team in enumerate(shuffled_teams, start=1):
            self.draftSlots.append(
                DraftSlot(league=self, team=team, position=index)
            )
        self.joinable = False

    def getStandings(self) -> dict:
        standings={}
        for team in list(self.teams):
            standings[team.id] = {
                "wins": team.wins,
                "losses": team.losses,
                "ties": team.ties
            }

        return standings

class FantasyLeagueMatch(Base):
    __tablename__ = "fantasyleaguematch"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    leagueId: Mapped[int] = mapped_column(ForeignKey("fantasyleague.id"), nullable=False)
    league: Mapped["FantasyLeague"] = relationship(back_populates="matches")

    week: Mapped[str] = mapped_column(nullable=False)

    homeId: Mapped[int] = mapped_column(ForeignKey("fantasyteam.id"), nullable=False)
    awayId: Mapped[int] = mapped_column(ForeignKey("fantasyteam.id"), nullable=False)

    homeTeam: Mapped["FantasyTeam"] = relationship(back_populates="homeMatches", foreign_keys=[homeId])
    awayTeam: Mapped["FantasyTeam"] = relationship(back_populates="awayMatches", foreign_keys=[awayId])

    homeScore: Mapped[int] = mapped_column(nullable=False)
    awayScore: Mapped[int] = mapped_column(nullable=False)


class FantasyTeam(Base):
    __tablename__ = "fantasyteam"

    id: Mapped[int] = mapped_column(nullable=False, primary_key=True)
    user: Mapped["User"] = relationship(back_populates="fantasyTeams")
    userId: Mapped[int] = mapped_column(ForeignKey("user.id"))
    league: Mapped["FantasyLeague"] = relationship(back_populates="teams")
    leagueId: Mapped[int] = mapped_column(ForeignKey("fantasyleague.id"), nullable=False)

    name: Mapped[str] = mapped_column(nullable=False)

    homeMatches: Mapped[list["FantasyLeagueMatch"]] = relationship(back_populates="homeTeam", foreign_keys=[FantasyLeagueMatch.homeId])
    awayMatches: Mapped[list["FantasyLeagueMatch"]] = relationship(back_populates="awayTeam", foreign_keys=[FantasyLeagueMatch.awayId])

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

    draftPicks: Mapped["DraftPick"] = relationship(back_populates="team")

class DraftSlot(Base):
    __tablename__ = "draft_slot"
    __table_args__ = (
        UniqueConstraint("league_id", "position", name="uq_draft_slot_league_position"),
        UniqueConstraint("league_id", "team_id", name="uq_draft_slot_league_team"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    league_id: Mapped[int] = mapped_column(ForeignKey("fantasyleague.id"), nullable=False)
    team_id: Mapped[int] = mapped_column(ForeignKey("fantasyteam.id"), nullable=False)
    position: Mapped[int] = mapped_column(nullable=False)

    league: Mapped["FantasyLeague"] = relationship(back_populates="draftSlots")
    team: Mapped["FantasyTeam"] = relationship()

class DraftPick(Base):
    __tablename__ = "draftpick"

    league: Mapped["FantasyLeague"] = relationship(back_populates="draftPicks")
    team: Mapped["FantasyTeam"] = relationship(back_populates="draftPicks")
    league_id: Mapped[int] = mapped_column(ForeignKey("fantasyleague.id"), nullable=False)
    team_id: Mapped[int] = mapped_column(ForeignKey("fantasyteam.id"), nullable=False)

    pickNumber: Mapped[int] = mapped_column(nullable=False)

class LeagueMemberAssociation(Base):
    __tablename__ = "league_member_association"
    
    userId: Mapped[int] = mapped_column(ForeignKey("user.id"), primary_key=True)
    leagueId: Mapped[int] = mapped_column(ForeignKey("fantasyleague.id"), primary_key=True)

def init_db():
    Base.metadata.create_all(engine)