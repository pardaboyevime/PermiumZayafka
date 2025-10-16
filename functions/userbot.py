import asyncio
from pyrogram import Client
from pyrogram.errors import UserChannelsTooMuch, FloodWait
import random
import json
from datetime import datetime, timedelta
import os
from database.database import get_database

api_id = 23448459
api_hash = "8c900f04cfb67cff233872a102cbb3ef"

os.makedirs("sessions", exist_ok=True)


async def get_chat(app, chat_id):
    try:
        chat = await app.get_chat(chat_id)
        return {
            "id": chat.id,
            "title": chat.title,
            "username": chat.username,
            "type": str(chat.type),
            "members_count": chat.members_count if hasattr(chat, 'members_count') else None,
            "description": chat.description if hasattr(chat, 'description') else None
        }
    except Exception as e:
        print(f"Error getting chat {chat_id}: {e}")
        return None

async def get_chat_members(app, chat_id, limit=None, query=None, filter=None):
    if not chat_id:
        print("❌ chat_id None bo'lishi mumkin emas")
        return None

    try:
        members = []
        kwargs = {"chat_id": chat_id}
        if limit is not None:
            kwargs["limit"] = limit
        if query is not None:
            kwargs["query"] = query
        if filter is not None:
            kwargs["filter"] = filter
        async for member in app.get_chat_members(**kwargs):
            code = getattr(member.user, 'phone_number', '').split()[0] if getattr(member.user, 'phone_number', None) else None
            members.append({
                "user_id": member.user.id,
                "user_name": member.user.first_name,
                "user_username": member.user.username,
                "status": str(member.status),
                "joined_date": member.joined_date,
                "bio": getattr(member.user, 'bio', None),
                "phone": code if code else None,
                "is_bot": member.user.is_bot,
                "is_premium": getattr(member.user, 'is_premium', False),
                "is_verified": getattr(member.user, 'is_verified', False),
                "is_restricted": getattr(member.user, 'is_restricted', False),
                "is_scam": getattr(member.user, 'is_scam', False),
                "is_fake": getattr(member.user, 'is_fake', False)
            })

        return {
            "total_count": len(members),
            "members": members
        }
    except Exception as e:
        print(f"❌ Error getting members for chat {chat_id}: {e}")
        return None


async def get_chat_join_requests(app, chat_id, limit=None, query=None, start_date=None, end_date=None):
    if not chat_id:
        print("❌ chat_id None bo'lishi mumkin emas")
        return None

    try:
        join_requests = []
        kwargs = {"chat_id": chat_id}
        if limit is not None:
            kwargs["limit"] = limit
        if query is not None:
            kwargs["query"] = query
            
        async for join_request in app.get_chat_join_requests(**kwargs):
            request_date = join_request.date.replace(second=0, microsecond=0)
            
            if start_date and request_date < start_date:
                continue
            if end_date and request_date > end_date:
                continue
                
            join_requests.append({
                "user_id": join_request.user.id,
                "user_name": join_request.user.first_name,
                "user_username": join_request.user.username,
                "date": request_date,
                "bio": getattr(join_request.user, 'bio', None),
                "request_text": getattr(join_request, 'bio', None)
            })

        return {
            "total_count": len(join_requests),
            "requests": join_requests
        }

    except Exception as e:
        print(f"❌ Error getting join requests for chat {chat_id}: {e}")
        return None

async def filter_nakrutka_requests(requests, time_window_minutes=1, max_requests=4):
    if not requests:
        return [], []
    
    filtered_requests = []
    nakrutka_requests = []
    
    requests_by_time = {}
    
    for request in requests:
        request_time = request['date'].replace(second=0, microsecond=0)
        time_key = request_time.strftime('%Y-%m-%d %H:%M')
        
        if time_key not in requests_by_time:
            requests_by_time[time_key] = []
        requests_by_time[time_key].append(request)
    
    for time_key, time_requests in requests_by_time.items():
        if len(time_requests) >= max_requests:
            nakrutka_requests.extend(time_requests)
        else:
            filtered_requests.extend(time_requests)
    
    return filtered_requests, nakrutka_requests

async def approve_requests_batch(app, chat_id, requests, max_retries=3, delay_between=1):
    approved_count = 0
    failed_count = 0
    skipped_count = 0
    
    batch_size = 50
    for i in range(0, len(requests), batch_size):
        batch = requests[i:i + batch_size]
        tasks = [approve_request(app, chat_id, req['user_id'], max_retries) for req in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if result is True:
                approved_count += 1
            elif result is False:
                failed_count += 1
            else:
                skipped_count += 1
        
        print(f"Processed batch of {len(tasks)} requests")
        if delay_between > 0:
            await asyncio.sleep(delay_between)
    
    return {
        'approved': approved_count,
        'failed': failed_count,
        'skipped': skipped_count,
        'total': len(requests)
    }

async def decline_requests_batch(app, chat_id, requests, max_retries=3, delay_between=1):
    declined_count = 0
    failed_count = 0
    
    batch_size = 50
    for i in range(0, len(requests), batch_size):
        batch = requests[i:i + batch_size]
        tasks = [decline_request(app, chat_id, req['user_id'], max_retries) for req in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for result in results:
            if result is True:
                declined_count += 1
            else:
                failed_count += 1
        
        print(f"Processed batch of {len(tasks)} requests")
        if delay_between > 0:
            await asyncio.sleep(delay_between)
    
    return {
        'declined': declined_count,
        'failed': failed_count,
        'total': len(requests)
    }

async def approve_request(app, chat_id, user_id, max_retries=3):
    for attempt in range(max_retries):
        try:
            result = await app.approve_chat_join_request(chat_id, user_id)
            if result:
                print(f"Successfully approved join request for user {user_id}")
            return True
        except UserChannelsTooMuch:
            print(f"Skipping user {user_id} - User is in too many channels")
            return False
        except FloodWait as e:
            wait_time = e.value
            print(f"FloodWait: Waiting for {wait_time} seconds")
            await asyncio.sleep(wait_time)
            continue
        except Exception as e:
            if "429" in str(e) or "flood" in str(e).lower():
                wait_time = random.uniform(30, 60)
                print(f"Flood limit reached, waiting for {wait_time:.1f} seconds...")
                await asyncio.sleep(wait_time)
                continue
            elif "connection" in str(e).lower() or "network" in str(e).lower():
                if attempt < max_retries - 1:
                    wait_time = random.uniform(1, 3)
                    print(f"Connection error, retrying in {wait_time:.1f} seconds...")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    print(f"Failed to approve user {user_id} after {max_retries} attempts")
                    return False
            else:
                print(f"Error approving user {user_id}: {e}")
                return False

async def decline_request(app, chat_id, user_id, max_retries=3):
    for attempt in range(max_retries):
        try:
            result = await app.decline_chat_join_request(chat_id, user_id)
            if result:
                print(f"Successfully declined join request for user {user_id}")
            return True
        except FloodWait as e:
            wait_time = e.value
            print(f"FloodWait: Waiting for {wait_time} seconds")
            await asyncio.sleep(wait_time)
            continue
        except Exception as e:
            if "429" in str(e) or "flood" in str(e).lower():
                wait_time = random.uniform(30, 60)
                print(f"Flood limit reached, waiting for {wait_time:.1f} seconds...")
                await asyncio.sleep(wait_time)
                continue
            elif "connection" in str(e).lower() or "network" in str(e).lower():
                if attempt < max_retries - 1:
                    wait_time = random.uniform(1, 3)
                    print(f"Connection error, retrying in {wait_time:.1f} seconds...")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    print(f"Failed to decline user {user_id} after {max_retries} attempts")
                    return False
            else:
                print(f"Error declining user {user_id}: {e}")
                return False

async def process_join_requests_with_filters(app, chat_id, action='approve', days_back=None, filter_nakrutka=True):
    try:
        end_date = datetime.now().replace(second=0, microsecond=0)
        start_date = None
        
        if days_back:
            start_date = end_date - timedelta(days=days_back)
        
        requests_data = await get_chat_join_requests(app, chat_id, start_date=start_date, end_date=end_date)
        
        if not requests_data or not requests_data['requests']:
            return {
                'status': 'no_requests',
                'message': 'So\'rovlar topilmadi'
            }
        
        all_requests = requests_data['requests']
        filtered_requests = all_requests
        nakrutka_requests = []
        
        if filter_nakrutka:
            filtered_requests, nakrutka_requests = await filter_nakrutka_requests(all_requests)
        
        if action == 'approve':
            if filtered_requests:
                result = await approve_requests_batch(app, chat_id, filtered_requests)
            else:
                result = {'approved': 0, 'failed': 0, 'skipped': 0, 'total': 0}
        else:
            if filtered_requests:
                result = await decline_requests_batch(app, chat_id, filtered_requests)
            else:
                result = {'declined': 0, 'failed': 0, 'total': 0}
        
        return {
            'status': 'success',
            'action': action,
            'total_requests': len(all_requests),
            'filtered_requests': len(filtered_requests),
            'nakrutka_requests': len(nakrutka_requests),
            'result': result,
            'time_period': f"{start_date.strftime('%Y-%m-%d %H:%M') if start_date else 'Barcha vaqt'} - {end_date.strftime('%Y-%m-%d %H:%M')}"
        }
        
    except Exception as e:
        print(f"Error processing join requests: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

async def process_join_requests_last_n(app, chat_id, action='approve', last_n=50, filter_nakrutka=True):
    try:
        requests_data = await get_chat_join_requests(app, chat_id, limit=last_n)
        if not requests_data or not requests_data.get('requests'):
            return {
                'status': 'no_requests',
                'message': 'So\'rovlar topilmadi'
            }
        all_requests = requests_data['requests']
        filtered_requests = all_requests
        nakrutka_requests = []
        if filter_nakrutka:
            filtered_requests, nakrutka_requests = await filter_nakrutka_requests(all_requests)
        if action == 'approve':
            result = await approve_requests_batch(app, chat_id, filtered_requests)
        else:
            result = await decline_requests_batch(app, chat_id, filtered_requests)
        return {
            'status': 'success',
            'action': action,
            'total_requests': len(all_requests),
            'filtered_requests': len(filtered_requests),
            'nakrutka_requests': len(nakrutka_requests),
            'result': result
        }
    except Exception as e:
        print(f"Error processing last N join requests: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

async def filter_join_requests_by_criteria(requests, filters=None):
    if not requests:
        return []
    
    if not filters:
        return requests
    
    filtered = requests
    
    if filters.get('premium_only'):
        filtered = [r for r in filtered if r.get('is_premium', False)]
    
    if filters.get('verified_only'):
        filtered = [r for r in filtered if r.get('is_verified', False)]
    
    if filters.get('exclude_bots'):
        filtered = [r for r in filtered if not r.get('is_bot', False)]
    
    if filters.get('exclude_scam'):
        filtered = [r for r in filtered if not r.get('is_scam', False)]
    
    if filters.get('exclude_fake'):
        filtered = [r for r in filtered if not r.get('is_fake', False)]
    
    if filters.get('exclude_restricted'):
        filtered = [r for r in filtered if not r.get('is_restricted', False)]
    
    if filters.get('min_join_date'):
        filtered = [r for r in filtered if r.get('joined_date') and r['joined_date'] >= filters['min_join_date']]
    
    if filters.get('max_join_date'):
        filtered = [r for r in filtered if r.get('joined_date') and r['joined_date'] <= filters['max_join_date']]
    
    return filtered

async def get_join_requests_with_filters(app, chat_id, filters=None, limit=None):
    try:
        requests_data = await get_chat_join_requests(app, chat_id, limit=limit)
        
        if not requests_data or not requests_data['requests']:
            return {
                'status': 'no_requests',
                'message': 'So\'rovlar topilmadi',
                'total': 0,
                'filtered': 0,
                'requests': []
            }
        
        all_requests = requests_data['requests']
        
        if filters:
            filtered_requests = await filter_join_requests_by_criteria(all_requests, filters)
        else:
            filtered_requests = all_requests
        
        return {
            'status': 'success',
            'total': len(all_requests),
            'filtered': len(filtered_requests),
            'requests': filtered_requests
        }
        
    except Exception as e:
        print(f"Error getting filtered join requests: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

async def process_filtered_requests(app, chat_id, action='approve', filters=None, batch_size=50, delay=1):
    try:
        requests_data = await get_join_requests_with_filters(app, chat_id, filters)
        
        if requests_data['status'] != 'success':
            return requests_data
        
        requests = requests_data['requests']
        
        if not requests:
            return {
                'status': 'no_filtered_requests',
                'message': 'Filter natijasida so\'rovlar topilmadi'
            }
        
        if action == 'approve':
            result = await approve_requests_batch(app, chat_id, requests, delay_between=delay)
        else:
            result = await decline_requests_batch(app, chat_id, requests, delay_between=delay)
        
        return {
            'status': 'success',
            'action': action,
            'total_requests': requests_data['total'],
            'filtered_requests': len(requests),
            'result': result,
            'filters_applied': filters
        }
        
    except Exception as e:
        print(f"Error processing filtered requests: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

async def get_join_requests_statistics(app, chat_id, days_back=7):
    try:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        
        requests_data = await get_chat_join_requests(app, chat_id, start_date=start_date, end_date=end_date)
        
        if not requests_data or not requests_data['requests']:
            return {
                'status': 'no_data',
                'period': f"{start_date.strftime('%Y-%m-%d')} - {end_date.strftime('%Y-%m-%d')}",
                'total_requests': 0,
                'daily_stats': {},
                'user_stats': {}
            }
        
        requests = requests_data['requests']
        
        daily_stats = {}
        user_stats = {}
        
        for request in requests:
            date_key = request['date'].strftime('%Y-%m-%d')
            user_id = request['user_id']
            
            if date_key not in daily_stats:
                daily_stats[date_key] = 0
            daily_stats[date_key] += 1
            
            if user_id not in user_stats:
                user_stats[user_id] = 0
            user_stats[user_id] += 1
        
        total_users = len(user_stats)
        avg_requests_per_user = len(requests) / total_users if total_users > 0 else 0
        
        return {
            'status': 'success',
            'period': f"{start_date.strftime('%Y-%m-%d')} - {end_date.strftime('%Y-%m-%d')}",
            'total_requests': len(requests),
            'total_users': total_users,
            'avg_requests_per_user': round(avg_requests_per_user, 2),
            'daily_stats': daily_stats,
            'user_stats': user_stats,
            'top_users': sorted(user_stats.items(), key=lambda x: x[1], reverse=True)[:10]
        }
        
    except Exception as e:
        print(f"Error getting statistics: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

async def get_channel_overview(app, chat_id):
    try:
        chat_info = await get_chat(app, chat_id)
        members_data = await get_chat_members(app, chat_id, limit=100)
        requests_data = await get_chat_join_requests(app, chat_id, limit=100)
        
        overview = {
            'channel_info': chat_info,
            'members_count': members_data['total_count'] if members_data else 0,
            'pending_requests': requests_data['total_count'] if requests_data else 0,
            'last_updated': datetime.now().isoformat()
        }
        
        if members_data and members_data['members']:
            premium_count = sum(1 for m in members_data['members'] if m.get('is_premium', False))
            verified_count = sum(1 for m in members_data['members'] if m.get('is_verified', False))
            bot_count = sum(1 for m in members_data['members'] if m.get('is_bot', False))
            
            overview.update({
                'premium_members': premium_count,
                'verified_members': verified_count,
                'bot_count': bot_count,
                'premium_percentage': round((premium_count / len(members_data['members'])) * 100, 2) if members_data['members'] else 0
            })
        
        return overview
        
    except Exception as e:
        print(f"Error getting channel overview: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

async def bulk_action_on_requests(app, chat_id, action='approve', user_ids=None, filters=None):
    try:
        if user_ids:
            requests_data = await get_chat_join_requests(app, chat_id)
            if not requests_data or not requests_data['requests']:
                return {'status': 'no_requests'}
            
            target_requests = [r for r in requests_data['requests'] if r['user_id'] in user_ids]
        elif filters:
            requests_data = await get_join_requests_with_filters(app, chat_id, filters)
            if requests_data['status'] != 'success':
                return requests_data
            target_requests = requests_data['requests']
        else:
            return {'status': 'error', 'message': 'user_ids yoki filters berilishi kerak'}
        
        if not target_requests:
            return {'status': 'no_target_requests'}
        
        if action == 'approve':
            result = await approve_requests_batch(app, chat_id, target_requests)
        else:
            result = await decline_requests_batch(app, chat_id, target_requests)
        
        return {
            'status': 'success',
            'action': action,
            'target_count': len(target_requests),
            'result': result
        }
        
    except Exception as e:
        print(f"Error in bulk action: {e}")
        return {
            'status': 'error',
            'message': str(e)
        }

"""
async def main():
    async with Client("../sessions/my_account2", api_id, api_hash) as app:
        #await app.send_message(chat_id="me", text="Greetings from **Pyrogram**!")
        
        print("Getting list of chats...")
        async for dialog in app.get_dialogs():
            if str(dialog.chat.id) == "2159513990" or str(dialog.chat.id) == "-1002159513990":
                try:
                    print(f"Topildi: {dialog.chat.title} ({dialog.chat.id})")
                    result = await get_chat_members(app, dialog.chat.id)
                    if result and result["members"]:
                        result["members"] = [
                            {**req, "joined_date": req["joined_date"].isoformat() if req["joined_date"] else None}
                            for req in result["members"]
                        ]
                    print(json.dumps(result, indent=2, ensure_ascii=False))
                            
                except Exception as e:
                    print(f"Error occurred: {e}")
                    await asyncio.sleep(10)


asyncio.run(main())"""