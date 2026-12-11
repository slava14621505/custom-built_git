from pathlib import Path


def help():
    for key, (val1, val2) in commands.items():
        print(key, val2)


def init_project_folder():
    print('enter the folder name')
    name_folder = str(input())
    Path(name_folder).mkdir(exist_ok=True)
    print('folder created')


commands = {
        'help': (help, '-- посмотреть доступные команды'),
        'new project': (init_project_folder, '-- создать новый проект')
    }


initial_message = 'To begin, enter "new project". If you need assistance, enter "help"'
print(initial_message)

while True:
    user_input = str(input())
    action = commands.get(user_input)
    if action:
        action[0]()
    else:
        print('command not found')
