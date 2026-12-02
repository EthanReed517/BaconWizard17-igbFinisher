'''
This module is used to implement the Questionary module into igbFinisher. It abbreviates many of the Questionary operations to keep styling consistent and limit options to needed ones only.
'''


from pathlib import Path
import sys

import questionary
from questionary import prompt, Style, Validator, ValidationError

from arguments import args
import global_variables

SUCCESS_STYLE = 'fg:#3a96dd'
WARNING_STYLE = 'bold fg:#ffff00'
ERROR_STYLE = 'bold fg:#ff0000'
IMPORTANT_TEXT_STYLE = 'bold fg:#ffffff'
PLAIN_TEXT_STYLE = 'fg:#ffffff'
QUESTION_STYLE = Style([
    ('qmark', 'fg:#3a96dd bold'),
    ('question', 'bold'),
    ('answer', 'fg:#3a96dd bold'),
    ('pointer', 'fg:#3a96dd bold'),
    ('highlighted', 'fg:#3a96dd bold underline'),
    ('instruction', ''),
    ('text', ''),
    ('disabled', 'fg:#858585 italic')
])


def print_plain(message):
    '''This function prints plain text without formatting.'''
    if not args.quiet_mode:
        questionary.print(message, style = None)


def print_important(message):
    '''This function prints important text, like a title.'''
    if args.quiet_mode:
        print(message, flush=True)
    else:
        questionary.print(message, style = PLAIN_TEXT_STYLE)


def print_success(message, **kwargs):
    '''This function prints a success message with an optional pause.'''
    if args.quiet_mode:
        print(message, flush=True)
    else:
        questionary.print(message, style = SUCCESS_STYLE)
        if kwargs.get('pause', False) == True:
            press_any_key(None)


def print_warning(message, **kwargs):
    '''This function prints a warning message with a default pause that can be skipped.'''
    # Update the message string with a "Warning: " prefix so that I don't have to add this to every single warning prompt.
    message = f'Warning: {message}'
    if args.quiet_mode:
        print(message, file=sys.stderr, flush=True)
    else:
        questionary.print(message, style = WARNING_STYLE)
        if kwargs.get('skip_pause', False) == False:
            press_any_key('Press any key to acknowledge this warning and proceed')


def add_period(message):
    '''This function adds a period and space as needed to the end of a string.'''
    if ((message.endswith('. ')) or (message.endswith('\n'))):
        pass
    elif message.endswith('.'):
        message += ' '
    else:
        message += '. '
    return message


def print_error(message, **kwargs):
    '''This function prints an error message.'''
    # Update the message string with an "ERROR: " prefix so that I don't have to add this to every single warning prompt.
    message = f'ERROR: {message}'
    # Show the error text if needed.
    if kwargs.get('error_text', None) is not None:
        message = add_period(message)
        message += f'Error text:\n\n{kwargs['error_text']}\n\n'
    # Add information if I need to be contacted.
    if kwargs.get('contact_creator', False) == True:
        message = add_period(message)
        message += f'Please contact {global_variables.APP_AUTHOR} to report this error.'
    # Set the exit information, but don't exit yet.
    if kwargs.get('system_exit', False) == True:
        message = add_period(message)
        if args.quiet_mode:
            message += 'The process was aborted.'
        else:
            message += 'The program will now close.'
    if args.quiet_mode:
        print(message, file=sys.stderr, flush=True)
    else:
        questionary.print(message, style = ERROR_STYLE)
    # Determine if it's necessary to pause before proceeding. The default is that it is necessary.
    if kwargs.get('skip_pause', False) == False:
        press_any_key('Press any key to acknowledge this error and proceed')
    # Exit if needed.
    if kwargs.get('system_exit', False) == True:
        raise SystemExit(1)


def print_debug(variable_name, variable_value, **kwargs):
    '''This function prints a debug statement.'''
    if isinstance(variable_value, dict):
        print_plain(f'DEBUG: {variable_name} = {{')
        for key, value in variable_value.items():
            print_plain(f'    {key}: {value} (type: {type(value)})')
        print_plain('}')
    elif isinstance(variable_value, list):
        print_plain(f'DEBUG: {variable_name} = [')
        for item in variable_value:
            print_plain(f'    {item} (type: {type(item)})')
        print_plain(']')
    else:
        print_plain(f'DEBUG: {variable_name}: {variable_value} (type: {type(variable_value)})')


def press_any_key(message):
    '''
    This function gives the user a prompt to press any key to continue.
    "None" displays the default "Press any key to continue. . ."
    '''
    if message is not None:
        # Add the appropriate type of ellipses if needed.
        if not(message.endswith('. . .')):
            if message.endswith('...'):
                message.replace('...', '')
            if message.endswith('.'):
                message = message[0:-1]
            message += '. . .'
    questionary.press_any_key_to_continue(message).ask()


def select(question, options, **kwargs):
    '''This function displays a question with choices.'''
    answer = questionary.select(
        question,
        choices = options,
        pointer = '>',
        style = QUESTION_STYLE,
        default = kwargs.get('default_choice', None)
    ).ask()
    return answer


def text_input(question, **kwargs):
    '''This function allows the user to input text.'''
    answer = questionary.text(
        question,
        style = QUESTION_STYLE,
        default = kwargs.get('default_choice', ''),
        validate = kwargs.get('validator', None)
    ).ask()
    return answer


def path_input(question, **kwargs):
    '''This function allows the user to input a file path.'''
    answer = questionary.path(
        question,
        style = QUESTION_STYLE,
        default = kwargs.get('default_choice', ''),
        validate = kwargs.get('validator', None)
    ).ask()
    # Convert to a pathlib Path.
    return Path(answer)


def confirm(question, **kwargs):
    '''This function asks a confirmation question.'''
    answer = questionary.confirm(
        question,
        style = QUESTION_STYLE,
        default = kwargs.get('default_choice', None)
    ).ask()
    return answer


def skin_number_validator(number):
    '''This function validates a user entering a skin number.'''
    if len(number) == 0:
        return 'Please enter a number.'
    elif number.isnumeric() == False:
        return 'The skin number must be a number.'
    elif ((len(number) > 5) or (len(number) < 4)):
        return 'Skin numbers must be 4 or 5 digits long.'        
    elif not(0 <= int(number[0:-2]) <= 255):
        return 'The character number of the skin number (first 2-3 digits) must be between 00 and 255 (inclusive).'
    else:
        return True


def path_validator(path):
    '''This function validates a user entering a file path.'''
    if len(path) == 0:
        return 'Please enter a file path.'
    elif Path(path).exists() == False:
        return 'Path does not exist'
    else:
        return True


def validate_file_name_no_ext(name):
    '''This function validates a user entering a file path.'''
    if len(name) == 0:
        return 'Please enter a file name.'
    elif '/' in name:
        return 'Enter just a name, not a path.'
    elif '\\' in name:
        return 'Enter just a name, not a path.'
    elif name.endswith('.igb'):
        return 'Do not include a file extension.'
    else:
        return True