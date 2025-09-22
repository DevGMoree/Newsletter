import asyncio
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError, RPCError
from rich import print
from rich.panel import Panel
from rich.align import Align
from rich.table import Table
from tqdm import tqdm
import pyfiglet
import os
import socks
import history_db
import users_db

users_dbase = users_db.DB("users.db")
history_dbase = history_db.DB("history.db")

async def main():
    print(f"[bold red]{pyfiglet.figlet_format('NewsLetter')}[/bold red]")
    autor_panel = Panel(Align.center("By: DevGMore"), style='red')
    reg_need = False
    print(autor_panel)
    if users_dbase.check_all_users():
        users_table = Table(title="Учетные записи", style='red')
        users_table.add_column('ID', style='red')
        users_table.add_column('API ID', style='green')
        users_table.add_column('API HASH', style='green')
        users_table.add_column('Номер телефона', style='green')
        for i in users_dbase.check_all_users():
            users_table.add_row(str(i[0]), str(i[1]), i[2], i[3])
        print(users_table)
        print('[cyan]Введите ID учетной записи для входа или введите[/cyan] [blue]reg[/blue] для регистрации новой учетной записи: ')
        account_select_id = input()
        if account_select_id == 'reg':
            reg_need = True
        else:
            try:
                account_select_id = int(account_select_id)
                user = users_dbase.check_user(int(account_select_id))
            except ValueError:
                raise ValueError("Вы должны ввести число, либо же reg!")
            if user:
                session_id = f'session_{user[1]}'
                print('[cyan]Использовать прокси?[/cyan] (y/n): ')
                answer = input()
                proxy = None
                if answer.lower() == 'y':
                    try:
                        print('[cyan]Введите данные прокси (в формате login password ip port)[/cyan]: ')
                        proxy_splited = input().split()
                        proxy = (socks.SOCKS5, proxy_splited[2], int(proxy_splited[3]), True, proxy_splited[0], proxy_splited[1])
                    except:
                        raise Exception("Данные прокси введены неверно!")
                client = TelegramClient(session_id, user[1], user[2], proxy=proxy if proxy else None)
                await client.connect()
            else:
                raise Exception("Введите ID из списка, либо введите reg!")
        
    if reg_need or not users_dbase.check_all_users():
        print('[cyan]Введите API ID[/cyan]: ')
        api_id = int(input())
        session_id = f'session_{api_id}'
        print('[cyan]Введите API HASH[/cyan]: ')
        api_hash = input()
        
        print('[cyan]Использовать прокси?[/cyan] (y/n): ')
        answer = input()
        proxy = None
        if answer.lower() == 'y':
            try:
                print('[cyan]Введите данные прокси (в формате login password ip port)[/cyan]: ')
                proxy_splited = input().split()
                proxy = (socks.SOCKS5, proxy_splited[2], int(proxy_splited[3]), True, proxy_splited[0], proxy_splited[1])
            except:
                raise Exception("Данные прокси введены неверно!")

        client = TelegramClient(session_id, api_id, api_hash, proxy=proxy if proxy else None)
        await client.connect()
        if not await client.is_user_authorized():
            try:
                print('[blue]Введите номер телефона (в формате +123456789)[/blue]: ')
                phone_number = input()
                await client.send_code_request(phone_number)
                print('[blue]Введите код подтверждения из Telegram[/blue]: ')
                code = input()
                await client.sign_in(phone_number, code)
            except SessionPasswordNeededError:
                print("[blue]Введите облачный пароль[/blue]: ")
                password = input()
                await client.sign_in(password=password)
            users_dbase.add_user(api_id, api_hash, phone_number)
    
    print(Panel('Вход успешно выполнен!', title="System Info", style='green'))
    
    while True:
        table = Table(title="Меню")
        table.add_column("Номер", style='red')
        table.add_column("Действие", style='red')
        table.add_row("1", "Показать архивные чаты")
        table.add_row("2", "Сделать рассылку по архиву")
        table.add_row("3", "История рассылок")
        table.add_row("4", "Выйти")
        print(table)
        
        print('[cyan]Введите номер действия[/cyan]: ')
        choice = input()
        
        if choice == '1':
            try:
                archived_dialogs = await client.get_dialogs(folder=1)
            except Exception as e:
                print(f"[red]Ошибка при получении архива: {e}[/red]")
                continue
                
            if not archived_dialogs:
                print("[red]В архиве нет чатов![/red]")
                continue
                
            dialog_table = Table(title="Архивные чаты")
            dialog_table.add_column("№", style='red')
            dialog_table.add_column("Название", style='red')
            dialog_table.add_column("Тип", style='red')
            dialog_table.add_column("Участников", style='red')
            
            for i, dialog in enumerate(archived_dialogs, 1):
                try:
                    chat_type = "Канал" if dialog.is_channel else "Группа" if dialog.is_group else "Личный"
                    if hasattr(dialog.entity, 'participants_count'):
                        members_count = dialog.entity.participants_count
                    else:
                        members_count = "N/A"
                        
                    dialog_table.add_row(str(i), dialog.name, chat_type, str(members_count))
                except:
                    dialog_table.add_row(str(i), "Недоступно", "Неизвестно", "N/A")
            
            print(dialog_table)
            
        elif choice == '2':
            print('[cyan]Введите сообщение для рассылки:[/cyan] ')
            message = input()
            try:
                archived_dialogs = await client.get_dialogs(folder=1)
            except Exception as e:
                print(f"[red]Ошибка при получении архива: {e}[/red]")
                continue
            
            if not archived_dialogs:
                print("[red]В архиве нет чатов для рассылки![/red]")
                continue
            
            message_sended = 0
            total_chats = len(archived_dialogs)
            
            print(f"[cyan]Начинаю рассылку на {total_chats} чатов в архиве...[/cyan]")
            
            for i, dialog in enumerate(archived_dialogs, 1):
                try:
                    await client.send_message(entity=dialog.entity, message=message)
                    message_sended += 1
                    print(f'[green][{i}/{total_chats}] Отправлено в: {dialog.name}[/green]')
                    history_dbase.add_history(message)
                    if i < total_chats:
                        await asyncio.sleep(1)
                        
                except Exception as e:
                    print(f'[red][{i}/{total_chats}] Ошибка в {dialog.name}: {e}[/red]')
            
            print(f'[green]Рассылка завершена! Успешно отправлено: {message_sended}/{total_chats}[/green]')
        
        elif choice == '3':
            if history_dbase.check_all_history():
                history_table = Table(title="История рассылок", style='red')
                history_table.add_column("ID", style='red')
                history_table.add_column("Текст", style='green')
                for _id, text in history_dbase.check_all_history():
                    history_table.add_row(str(_id), text)
                print(history_table)
                print("[cyan]Введите ID для выбора рассылки и q для выхода в меню[/cyan]")
                selected_id = input()
                if selected_id == 'q':
                    continue
                else:
                    try:
                        selected_history = history_dbase.check_history(int(selected_id))
                    except ValueError:
                        print(Panel("Вы должны ввести число!", title="System Error", style='red'))
                        continue
                    print(f'[green]Выбрана рассылка c ID {selected_history[0]} с текстом {selected_history[1]}.')
                    action_table = Table(title="Меню действий", style='red')
                    action_table.add_column('Номер', style='red')
                    action_table.add_column('Действие', style='green')
                    action_table.add_row('1', 'Удалить запись')
                    action_table.add_row('2', 'Повторить рассылку по данной записи')
                    action_table.add_row('3', 'Выйти в меню')
                    print(action_table)
                    print('[cyan]Введите номер действия[/cyan]')
                    action_num = input()
                    if action_num == '1':
                        for i in tqdm(range(1)):
                            history_dbase.delete_history(selected_history[0])
                        print('[green]Удаление завершено![/green]')
                    elif action_num == '2':
                        try:
                            archived_dialogs = await client.get_dialogs(folder=1)
                        except Exception as e:
                            print(f"[red]Ошибка при получении архива: {e}[/red]")
                            continue
                        
                        if not archived_dialogs:
                            print("[red]В архиве нет чатов для рассылки![/red]")
                            continue
                        
                        message_sended = 0
                        total_chats = len(archived_dialogs)
                        
                        print(f"[cyan]Начинаю рассылку на {total_chats} чатов в архиве...[/cyan]")
                        
                        for i, dialog in enumerate(archived_dialogs, 1):
                            try:
                                await client.send_message(entity=dialog.entity, message=selected_history[1])
                                message_sended += 1
                                print(f'[green][{i}/{total_chats}] Отправлено в: {dialog.name}[/green]')
                                if i < total_chats:
                                    await asyncio.sleep(1)
                            except Exception as e:
                                print(f'[red][{i}/{total_chats}] Ошибка в {dialog.name}: {e}[/red]')
                    elif action_num == '3':
                        continue
            else:
                print(Panel("В истории рассылок пусто!", title='System Warning', style='red'))
                continue
            
        elif choice == '4':
            await client.disconnect()
            print("[green]Выход...[/green]")
            break
        else:
            print("[red]Неверный выбор![/red]")

if __name__ == "__main__":
    asyncio.run(main())