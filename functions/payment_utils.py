from database.database import get_database
from database.models import PricingTier, User
from sqlalchemy import and_

def get_pricing_tier(request_count):
    db = get_database()
    session = db.SessionLocal()
    try:
        tier = session.query(PricingTier).filter(PricingTier.is_active == True).first()
        return tier
    finally:
        session.close()

def get_user_balance(user_id):
    db = get_database()
    session = db.SessionLocal()
    try:
        user = session.query(User).filter(User.user_id == user_id).first()
        if not user:
            return None
        return {
            'usd': user.balance_usd,
            'uzs': user.balance_uzs,
            'rub': user.balance_rub
        }
    finally:
        session.close()

def has_sufficient_balance(user_id, request_count):
    cost = calculate_cost(request_count)
    if not cost:
        return False
        
    balance = get_user_balance(user_id)
    if not balance:
        return False
    
    if balance['usd'] >= balance['uzs'] and balance['usd'] >= balance['rub']:
        return balance['usd'] >= cost['usd']
    elif balance['uzs'] >= balance['usd'] and balance['uzs'] >= balance['rub']:
        return balance['uzs'] >= cost['uzs']
    else:
        return balance['rub'] >= cost['rub']

def deduct_balance(user_id, amount_usd, amount_uzs, amount_rub):
    db = get_database()
    session = db.SessionLocal()
    try:
        user = session.query(User).filter(User.user_id == user_id).with_for_update().first()
        if not user:
            return False
            
        if user.balance_usd >= amount_usd and user.balance_uzs >= amount_uzs and user.balance_rub >= amount_rub:
            user.balance_usd -= amount_usd
            user.balance_uzs -= amount_uzs
            user.balance_rub -= amount_rub
            session.commit()
            return True
            
        return False
    except Exception as e:
        session.rollback()
        print(f"[ERROR] Error deducting balance: {e}")
        return False
    finally:
        session.close()

def calculate_cost(request_count):
    tier = get_pricing_tier(request_count)
    if not tier:
        return None
        
    return {
        'usd': tier.price_per_request_usd * request_count,
        'uzs': tier.price_per_request_uzs * request_count,
        'rub': tier.price_per_request_rub * request_count
    }

def deduct_cost_for_requests(user_id, request_count):
    cost = calculate_cost(request_count)
    if not cost:
        return False
        
    balance = get_user_balance(user_id)
    if not balance:
        return False
    
    if balance['usd'] >= balance['uzs'] and balance['usd'] >= balance['rub']:
        return deduct_balance(user_id, cost['usd'], 0, 0)
    elif balance['uzs'] >= balance['usd'] and balance['uzs'] >= balance['rub']:
        return deduct_balance(user_id, 0, cost['uzs'], 0)
    else:
        return deduct_balance(user_id, 0, 0, cost['rub'])

def deduct_cost_for_requests_with_details(user_id, request_count):
    cost = calculate_cost(request_count)
    if not cost:
        return {'success': False}
    balance = get_user_balance(user_id)
    if not balance:
        return {'success': False}
    if balance['usd'] >= balance['uzs'] and balance['usd'] >= balance['rub']:
        success = deduct_balance(user_id, cost['usd'], 0, 0)
        return {
            'success': success,
            'currency': 'USD',
            'amount': cost['usd'],
            'amounts': {'usd': cost['usd'], 'uzs': 0, 'rub': 0}
        }
    elif balance['uzs'] >= balance['usd'] and balance['uzs'] >= balance['rub']:
        success = deduct_balance(user_id, 0, cost['uzs'], 0)
        return {
            'success': success,
            'currency': 'UZS',
            'amount': cost['uzs'],
            'amounts': {'usd': 0, 'uzs': cost['uzs'], 'rub': 0}
        }
    else:
        success = deduct_balance(user_id, 0, 0, cost['rub'])
        return {
            'success': success,
            'currency': 'RUB',
            'amount': cost['rub'],
            'amounts': {'usd': 0, 'uzs': 0, 'rub': cost['rub']}
        }
