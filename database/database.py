from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from typing import Optional, List
from datetime import datetime
from .models import Base, User, Channel, Application, JoinRequest, PricingTier, Transaction, Message, PyrogramSession, PaymentTransaction, StarsPrice, JoinRequestStat, PaymentChecker

class Database:
    def __init__(self, db_url: str = "sqlite:///bot_database.db"):
        self.db_url = db_url
        self.engine = create_engine(db_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        Base.metadata.create_all(bind=self.engine)
        self._create_default_pricing_tiers()
        self._create_default_stars_price()
    
    def _create_default_pricing_tiers(self):
        session = self.SessionLocal()
        try:
            existing_tiers = session.query(PricingTier).count()
            if existing_tiers == 0:
                default_tier = PricingTier(
                    price_per_request_usd=2.0,
                    price_per_request_uzs=20000.0,
                    price_per_request_rub=150.0,
                    description="1000 ta so'rov uchun narx"
                )
                session.add(default_tier)
                session.commit()
        except Exception as e:
            print(f"Error creating default pricing tier: {e}")
            session.rollback()
        finally:
            session.close()
    
    def _create_default_stars_price(self):
        session = self.SessionLocal()
        try:
            existing_price = session.query(StarsPrice).count()
            if existing_price == 0:
                default_price = StarsPrice(
                    price_per_star_usd=0.001,
                    price_per_star_uzs=10.0,
                    price_per_star_rub=0.075
                )
                session.add(default_price)
                session.commit()
        except Exception as e:
            print(f"Error creating default stars price: {e}")
            session.rollback()
        finally:
            session.close()
    
    def get_session(self) -> Session:
        return self.SessionLocal()
    
    def add_user(self, user_id: int, username: str, first_name: str, 
                 last_name: str = None, language_code: str = None):
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.username = username
                user.first_name = first_name
                user.last_name = last_name
                user.language_code = language_code
                user.updated_at = datetime.utcnow()
            else:
                user = User(
                    user_id=user_id,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    language_code=language_code
                )
                session.add(user)
            session.commit()
            session.refresh(user)
            return user
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user(self, user_id: int) -> Optional[User]:
        session = self.get_session()
        try:
            return session.query(User).filter(User.user_id == user_id).first()
        finally:
            session.close()
    
    def get_all_users(self) -> List[User]:
        session = self.get_session()
        try:
            return session.query(User).order_by(User.created_at.desc()).all()
        finally:
            session.close()
    
    def update_user_balance(self, user_id: int, amount: float, currency: str = 'UZS'):
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                if currency == 'USD':
                    user.balance_usd += amount
                elif currency == 'UZS':
                    user.balance_uzs += amount
                elif currency == 'RUB':
                    user.balance_rub += amount
                session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def update_user_language(self, user_id: int, language_code: str):
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                user.language_code = language_code
                user.updated_at = datetime.utcnow()
                session.commit()
                print(f"Language updated successfully for user {user_id}: {language_code}")
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def add_channel(self, user_id: int, channel_name: str, channel_username: str = None, channel_id: int = None, chat_type: str = 'channel'):
        session = self.get_session()
        try:
            channel = Channel(
                user_id=user_id,
                channel_name=channel_name,
                channel_username=channel_username,
                channel_id=channel_id,
                chat_type=chat_type
            )
            session.add(channel)
            session.commit()
            session.refresh(channel)
            return channel
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user_channels(self, user_id: int) -> List[Channel]:
        session = self.get_session()
        try:
            return session.query(Channel).filter(Channel.user_id == user_id, Channel.is_active == True).all()
        finally:
            session.close()
    def get_channel_info(self, id: int):
        session = self.get_session()
        try:
            return session.query(Channel).filter(Channel.id == id).first()
        finally:
            session.close()
    
    def get_channel_info_by_channel_id(self, channel_id: int):
        session = self.get_session()
        try:
            return session.query(Channel).filter(Channel.channel_id == channel_id).first()
        finally:
            session.close()
    
    def delete_channel(self, channel_id: int, user_id: int) -> bool:
        session = self.get_session()
        try:
            channel = session.query(Channel).filter(
                Channel.channel_id == channel_id,
                Channel.user_id == user_id
            ).first()
            
            if channel:
                channel.is_active = False
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def add_application(self, user_id: int, channel_id: int, message_text: str = None):
        session = self.get_session()
        try:
            application = Application(
                user_id=user_id,
                channel_id=channel_id,
                message_text=message_text
            )
            session.add(application)
            session.commit()
            session.refresh(application)
            return application
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_channel_applications(self, channel_id: int) -> List[Application]:
        session = self.get_session()
        try:
            return session.query(Application).filter(Application.channel_id == channel_id).all()
        finally:
            session.close()
    
    def update_application_status(self, application_id: int, status: str):
        session = self.get_session()
        try:
            application = session.query(Application).filter(Application.id == application_id).first()
            if application:
                application.status = status
                application.updated_at = datetime.utcnow()
                session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def add_join_request(self, user_id: int, channel_id: int, request_text: str = None):
        session = self.get_session()
        try:
            join_request = JoinRequest(
                user_id=user_id,
                channel_id=channel_id,
                request_text=request_text
            )
            session.add(join_request)
            session.commit()
            session.refresh(join_request)
            return join_request
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_channel_join_requests(self, channel_id: int) -> List[JoinRequest]:
        session = self.get_session()
        try:
            return session.query(JoinRequest).filter(JoinRequest.channel_id == channel_id).all()
        finally:
            session.close()
    
    def update_join_request_status(self, request_id: int, status: str):
        session = self.get_session()
        try:
            join_request = session.query(JoinRequest).filter(JoinRequest.id == request_id).first()
            if join_request:
                join_request.status = status
                join_request.updated_at = datetime.utcnow()
                session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_pricing_tiers(self) -> List[PricingTier]:
        session = self.get_session()
        try:
            return session.query(PricingTier).filter(PricingTier.is_active == True).all()
        finally:
            session.close()
    
    def get_price_for_requests(self, request_count: int, currency: str = 'UZS') -> float:
        session = self.get_session()
        try:
            tier = session.query(PricingTier).filter(PricingTier.is_active == True).first()
            if tier:
                if currency == 'USD':
                    return tier.price_per_request_usd
                elif currency == 'UZS':
                    return tier.price_per_request_uzs
                elif currency == 'RUB':
                    return tier.price_per_request_rub
            return 20.0  
        finally:
            session.close()
    
    def add_transaction(self, user_id: int, amount: float, transaction_type: str, currency: str = 'UZS', description: str = None):
        session = self.get_session()
        try:
            transaction = Transaction(
                user_id=user_id,
                amount=amount,
                currency=currency,
                transaction_type=transaction_type,
                description=description
            )
            session.add(transaction)
            
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                if currency == 'USD':
                    user.balance_usd += amount
                elif currency == 'UZS':
                    user.balance_uzs += amount
                elif currency == 'RUB':
                    user.balance_rub += amount
            
            session.commit()
            session.refresh(transaction)
            return transaction
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_user_transactions(self, user_id: int) -> List[Transaction]:
        session = self.get_session()
        try:
            return session.query(Transaction).filter(Transaction.user_id == user_id).order_by(Transaction.created_at.desc()).all()
        finally:
            session.close()

    def debug_user_language(self, user_id: int) -> dict:
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                return {
                    "user_id": user.user_id,
                    "language_code": user.language_code,
                    "first_name": user.first_name
                }
            return None
        finally:
            session.close()
    
    def add_pyrogram_session(self, phone_number: str, session_path: str, phone_code_hash: str = None, string_session: str = None, notes: str = None) -> PyrogramSession:
        session = self.get_session()
        try:
            pyrogram_session = PyrogramSession(
                phone_number=phone_number,
                session_path=session_path,
                phone_code_hash=phone_code_hash,
                string_session=string_session,
                notes=notes
            )
            session.add(pyrogram_session)
            session.commit()
            session.refresh(pyrogram_session)
            return pyrogram_session
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_pyrogram_session(self, session_id: int) -> Optional[PyrogramSession]:
        session = self.get_session()
        try:
            return session.query(PyrogramSession).filter(PyrogramSession.id == session_id).first()
        finally:
            session.close()
    
    def get_pyrogram_session_by_phone(self, phone_number: str) -> Optional[PyrogramSession]:
        session = self.get_session()
        try:
            return session.query(PyrogramSession).filter(PyrogramSession.phone_number == phone_number).first()
        finally:
            session.close()
    
    def get_all_pyrogram_sessions(self) -> List[PyrogramSession]:
        session = self.get_session()
        try:
            return session.query(PyrogramSession).order_by(PyrogramSession.created_at.desc()).all()
        finally:
            session.close()
    
    def get_active_pyrogram_sessions(self) -> List[PyrogramSession]:
        session = self.get_session()
        try:
            return session.query(PyrogramSession).filter(PyrogramSession.is_active == True).order_by(PyrogramSession.created_at.desc()).all()
        finally:
            session.close()
    
    def get_free_pyrogram_session(self) -> Optional[PyrogramSession]:
        session = self.get_session()
        try:
            busy_session_ids = session.query(Application.session_id).filter(
                Application.session_id.isnot(None),
                Application.status == 'pending',
                Application.is_cancelled == False
            )
            return session.query(PyrogramSession).filter(
                PyrogramSession.is_active == True,
                ~PyrogramSession.id.in_(busy_session_ids)
            ).order_by(PyrogramSession.last_used.asc().nullsfirst()).first()
        finally:
            session.close()
    
    def get_latest_pending_application(self, user_id: int, channel_id: int) -> Optional[Application]:
        session = self.get_session()
        try:
            return (
                session.query(Application)
                .filter(
                    Application.user_id == user_id,
                    Application.channel_id == channel_id,
                    Application.is_cancelled == False,
                    Application.status == 'pending'
                )
                .order_by(Application.created_at.desc())
                .first()
            )
        finally:
            session.close()
    
    def assign_session_to_application(self, application_id: int, session_id: int) -> bool:
        session = self.get_session()
        try:
            application = session.query(Application).filter(Application.id == application_id).first()
            if not application:
                return False
            application.session_id = session_id
            application.updated_at = datetime.utcnow()
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def update_pyrogram_session(self, session_id: int, **kwargs) -> bool:
        session = self.get_session()
        try:
            pyrogram_session = session.query(PyrogramSession).filter(PyrogramSession.id == session_id).first()
            if pyrogram_session:
                for key, value in kwargs.items():
                    if hasattr(pyrogram_session, key):
                        setattr(pyrogram_session, key, value)
                pyrogram_session.last_used = datetime.utcnow()
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def delete_pyrogram_session(self, session_id: int) -> bool:
        session = self.get_session()
        try:
            pyrogram_session = session.query(PyrogramSession).filter(PyrogramSession.id == session_id).first()
            if pyrogram_session:
                session.delete(pyrogram_session)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def deactivate_pyrogram_session(self, session_id: int) -> bool:
        return self.update_pyrogram_session(session_id, is_active=False)

    def add_payment_transaction(self, user_id: int, payment_method: str, amount: float, 
                               random_amount: float, card_number: str = None, 
                               card_name: str = None, card_bank: str = None) -> PaymentTransaction:
        session = self.get_session()
        try:
            payment_transaction = PaymentTransaction(
                user_id=user_id,
                payment_method=payment_method,
                amount_uzs=amount,
                random_amount=random_amount,
                total_amount_uzs=amount + random_amount,
                card_number=card_number,
                card_name=card_name,
                card_bank=card_bank
            )
            session.add(payment_transaction)
            session.commit()
            session.refresh(payment_transaction)
            transaction_id = payment_transaction.id
            session.close()
            
            return self.get_payment_transaction(transaction_id)
        except Exception as e:
            session.rollback()
            session.close()
            raise e

    def get_user_active_payment_transactions(self, user_id: int) -> List[PaymentTransaction]:
        session = self.get_session()
        try:
            return session.query(PaymentTransaction).filter(
                PaymentTransaction.user_id == user_id,
                PaymentTransaction.status == 'pending'
            ).all()
        finally:
            session.close()

    def update_payment_transaction_status(self, transaction_id: int, status: str) -> bool:
        session = self.get_session()
        try:
            transaction = session.query(PaymentTransaction).filter(PaymentTransaction.id == transaction_id).first()
            if transaction:
                transaction.status = status
                transaction.updated_at = datetime.utcnow()
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_payment_transaction(self, transaction_id: int) -> Optional[PaymentTransaction]:
        session = self.get_session()
        try:
            return session.query(PaymentTransaction).filter(PaymentTransaction.id == transaction_id).first()
        finally:
            session.close()

    def get_stars_price(self) -> Optional[StarsPrice]:
        session = self.get_session()
        try:
            return session.query(StarsPrice).filter(StarsPrice.is_active == True).first()
        finally:
            session.close()

    def update_stars_price(self, new_price_usd: float, new_price_uzs: float, new_price_rub: float) -> bool:
        session = self.get_session()
        try:
            current_price = session.query(StarsPrice).filter(StarsPrice.is_active == True).first()
            
            if current_price:
                current_price.is_active = False
                current_price.updated_at = datetime.utcnow()
            
            new_stars_price = StarsPrice(
                price_per_star_usd=new_price_usd,
                price_per_star_uzs=new_price_uzs,
                price_per_star_rub=new_price_rub,
                is_active=True
            )
            
            session.add(new_stars_price)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_stars_price_history(self) -> List[StarsPrice]:
        session = self.get_session()
        try:
            return session.query(StarsPrice).order_by(StarsPrice.created_at.desc()).all()
        finally:
            session.close()

    def get_pending_humo_transactions(self) -> List[PaymentTransaction]:
        session = self.get_session()
        try:
            return session.query(PaymentTransaction).filter(
                PaymentTransaction.payment_method == "humo_uzcard",
                PaymentTransaction.status == "pending"
            ).all()
        finally:
            session.close()

    def get_user_balance(self, user_id: int, currency: str = 'UZS') -> float:
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                if currency == 'USD':
                    return user.balance_usd
                elif currency == 'UZS':
                    return user.balance_uzs
                elif currency == 'RUB':
                    return user.balance_rub
            return 0.0
        finally:
            session.close()

    def get_user_all_balances(self, user_id: int) -> dict:
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                return {
                    'USD': user.balance_usd,
                    'UZS': user.balance_uzs,
                    'RUB': user.balance_rub
                }
            return {'USD': 0.0, 'UZS': 0.0, 'RUB': 0.0}
        finally:
            session.close()

    def update_user_balance(self, user_id: int, currency: str, new_balance: float):
        session = self.get_session()
        try:
            user = session.query(User).filter(User.user_id == user_id).first()
            if user:
                if currency == 'USD':
                    user.balance_usd = new_balance
                elif currency == 'UZS':
                    user.balance_uzs = new_balance
                elif currency == 'RUB':
                    user.balance_rub = new_balance
                
                user.updated_at = datetime.utcnow()
                session.commit()
                session.refresh(user)
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def convert_currency(self, amount: float, from_currency: str, to_currency: str) -> float:
        rates = {
            'USD': {'UZS': 12500.0, 'RUB': 75.0},
            'UZS': {'USD': 0.00008, 'RUB': 0.006},
            'RUB': {'USD': 0.013, 'UZS': 166.67}
        }
        
        if from_currency == to_currency:
            return amount
        
        if from_currency in rates and to_currency in rates[from_currency]:
            return amount * rates[from_currency][to_currency]
        
        return amount  

    def log_join_request_stat(self, channel_id: int, session_name: str, action: str, interval_days: int, totals: dict):
        session = self.get_session()
        try:
            stat = JoinRequestStat(
                channel_id=channel_id,
                session_name=session_name,
                action=action,
                interval_days=interval_days,
                total_requests=totals.get('total_requests', 0),
                filtered_requests=totals.get('filtered_requests', 0),
                approved=totals.get('result', {}).get('approved', 0),
                declined=totals.get('result', {}).get('declined', 0),
                failed=totals.get('result', {}).get('failed', 0),
                skipped=totals.get('result', {}).get('skipped', 0)
            )
            session.add(stat)
            session.commit()
            return stat
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_join_request_stats(self, channel_id: int, limit: int = 20):
        session = self.get_session()
        try:
            return session.query(JoinRequestStat).filter(JoinRequestStat.channel_id == channel_id).order_by(JoinRequestStat.created_at.desc()).limit(limit).all()
        finally:
            session.close()

    def add_payment_checker(self, phone_number: str, session_path: str, notes: str = None) -> PaymentChecker:
        session = self.get_session()
        try:
            payment_checker = PaymentChecker(
                phone_number=phone_number,
                session_path=session_path,
                notes=notes
            )
            session.add(payment_checker)
            session.commit()
            session.refresh(payment_checker)
            return payment_checker
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_payment_checker(self, checker_id: int) -> Optional[PaymentChecker]:
        session = self.get_session()
        try:
            return session.query(PaymentChecker).filter(PaymentChecker.id == checker_id).first()
        finally:
            session.close()

    def get_all_payment_checkers(self) -> List[PaymentChecker]:
        session = self.get_session()
        try:
            return session.query(PaymentChecker).order_by(PaymentChecker.created_at.desc()).all()
        finally:
            session.close()

    def delete_payment_checker(self, checker_id: int) -> bool:
        session = self.get_session()
        try:
            checker = session.query(PaymentChecker).filter(PaymentChecker.id == checker_id).first()
            if checker:
                session.delete(checker)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

db = Database()

def get_database() -> Database:
    return db 

def get_session():
    return db.get_session()

def create_tables():
    db.create_tables()
