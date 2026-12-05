import cs304dbi as dbi

def edit_tag(conn, tag):
    '''Delete a tag and removes its links to all of a user's inputs.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
        ''')

def delete_tag(conn, tag):
    '''Delete a tag and removes its links to all of a user's inputs.'''