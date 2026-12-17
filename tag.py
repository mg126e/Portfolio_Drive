'''Helpers for retrieving, editing, and deleting tags.'''

import cs304dbi as dbi
import search as sch # handles search tag and titles

def get_tag_object(conn, sid, input_id, tag_id):
    '''Gets the tag object or a specific tag id owned by a logged-in user.
    Returns a dictionary with tag.
    '''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
        select tag.tag_id, tag.name, tag.description
        from input_to_tag
            inner join input using (input_id)
            inner join tag using (tag_id)
        where tag.tag_id = %s and tag.sid = %s
            and input.input_id = %s and input.sid = %s''',
        [tag_id, sid, input_id, sid])
        return curs.fetchone()

def update_tag(conn, sid, tag_id, new_name, new_description):
    '''Updates a tag with its new name and new description inputted by user.
    Returns nothing.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
        update tag
        set name=%s, description=%s
        where sid = %s and tag_id = %s''',
        [new_name, new_description, sid, tag_id])
        conn.commit()

def delete_tag_link(conn, tag_id):
    '''Delete a tag's link to all inputs in the input_to_tag table.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('delete from input_to_tag where tag_id=%s',[tag_id])

def delete_tag_object(conn, sid, tag_id):
    '''Delete a logged-in user's tag in the tag table
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('delete from tag where sid=%s and tag_id=%s',
            [sid, tag_id])

def delete_assocaited_tags(conn, sid, tags):
    '''Deletes any tags that are no longer linked to any input.'''
    with dbi.dict_cursor(conn) as curs:
        for tag in tags:
            curs.execute('select count(*) from input_to_tag where tag_id = %s',
                         [tag['tag_id']])
            if curs.fetchone()['count(*)'] == 0:
                delete_tag_object(conn, sid, tag['tag_id'])