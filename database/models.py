from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100))
    language_code = Column(String(10))
    balance_usd = Column(Float, default=0.0)
    balance_uzs = Column(Float, default=0.0)
    balance_rub = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    channels = relationship("Channel", back_populates="user")
    applications = relationship("Application", back_populates="user")
    join_requests = relationship("JoinRequest", back_populates="user")

class Channel(Base):
    __tablename__ = 'channels'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    channel_name = Column(String(200), nullable=False)
    channel_username = Column(String(100))
    channel_id = Column(Integer)
    chat_type = Column(String(20), default='channel')  # 'channel' yoki 'group'
    is_active = Column(Boolean, default=True)
    auto_approve_requests = Column(Boolean, default=False, nullable=False)
    log_join_requests = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="channels")
    applications = relationship("Application", back_populates="channel")
    join_requests = relationship("JoinRequest", back_populates="channel")

class Application(Base):
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    channel_id = Column(Integer, ForeignKey('channels.id'), nullable=False)
    session_id = Column(Integer, ForeignKey('pyrogram_sessions.id'), nullable=True)
    message_text = Column(Text)
    status = Column(String(20), default='pending')
    quantity = Column(Integer, nullable=True)
    interval_days = Column(Integer, nullable=True)
    is_nakrutka = Column(Boolean, default=False)
    is_cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="applications")
    channel = relationship("Channel", back_populates="applications")
    session = relationship("PyrogramSession", back_populates="applications")

class JoinRequest(Base):
    __tablename__ = 'join_requests'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    channel_id = Column(Integer, ForeignKey('channels.id'), nullable=False)
    request_text = Column(Text)
    status = Column(String(20), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="join_requests")
    channel = relationship("Channel", back_populates="join_requests")

class JoinRequestStat(Base):
    __tablename__ = 'join_request_stats'
    
    id = Column(Integer, primary_key=True)
    channel_id = Column(Integer, nullable=False)
    session_name = Column(String(200))
    action = Column(String(20), nullable=False)
    interval_days = Column(Integer)
    total_requests = Column(Integer, default=0)
    filtered_requests = Column(Integer, default=0)
    approved = Column(Integer, default=0)
    declined = Column(Integer, default=0)
    failed = Column(Integer, default=0)
    skipped = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

class PricingTier(Base):
    __tablename__ = 'pricing_tiers'
    
    id = Column(Integer, primary_key=True)
    price_per_request_usd = Column(Float, nullable=False)
    price_per_request_uzs = Column(Float, nullable=False)
    price_per_request_rub = Column(Float, nullable=False)
    description = Column(String(200))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), nullable=False, default='UZS')  # USD, UZS, RUB
    transaction_type = Column(String(20), nullable=False)
    description = Column(String(200))
    status = Column(String(20), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User")

class PaymentTransaction(Base):
    __tablename__ = 'payment_transactions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    payment_method = Column(String(20), nullable=False)
    amount_uzs = Column(Float, nullable=False)  # To'lov miqdori UZS da
    random_amount = Column(Float, nullable=False)
    total_amount_uzs = Column(Float, nullable=False)  # Jami summa UZS da
    status = Column(String(20), default='pending')
    card_number = Column(String(20))
    card_name = Column(String(100))
    card_bank = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User")

class Message(Base):
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    message_text = Column(Text, nullable=False)
    message_type = Column(String(20), default='text')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User")

class PyrogramSession(Base):
    __tablename__ = 'pyrogram_sessions'
    
    id = Column(Integer, primary_key=True)
    phone_number = Column(String(20), nullable=False, unique=True)
    phone_code_hash = Column(String(200))
    string_session = Column(Text)
    session_path = Column(String(200), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    last_used = Column(DateTime)
    notes = Column(String(500))
    
    applications = relationship("Application", back_populates="session")

class StarsPrice(Base):
    __tablename__ = 'stars_prices'
    
    id = Column(Integer, primary_key=True)
    price_per_star_usd = Column(Float, nullable=False, default=1.0)
    price_per_star_uzs = Column(Float, nullable=False, default=1.0)
    price_per_star_rub = Column(Float, nullable=False, default=1.0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PaymentChecker(Base):
    __tablename__ = 'payment_checkers'
    
    id = Column(Integer, primary_key=True)
    phone_number = Column(String(20), nullable=False, unique=True)
    session_path = Column(String(200), nullable=False)
    is_active = Column(Boolean, default=True)
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)