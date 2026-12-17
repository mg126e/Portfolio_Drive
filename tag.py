'''Helpers for retrieving, editing, and deleting tags.'''

import cs304dbi as dbi
import search as sch # handles search tag and titles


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

def get_tags_with_counts(conn, sid):
    '''Gets every tag owned by the user, with the number of items that are using it.
    Returns a list of dictionaries with tag id, name, description, and num,
    ordered by name'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select tag.tag_id, tag.name, tag.description,
                count(input_to_tag.input_id) as num
            from tag
                inner join input_to_tag using (tag_id)
                inner join input using (input_id)
            where tag.sid = %s 
                and input.sid = %s 
                and input.permission = 'private'
            group by tag.tag_id, tag.name, tag.description
            order by tag.name''',
            [sid, sid])
        return curs.fetchall()

def get_user_tag(conn, sid, tag_id):
    '''Gets one tag if it belongs to the item, whether or not any item is using it.
    Returns a dictionary with tag id, name, description, or None'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select tag_id, name, description
            from tag
            where sid = %s and tag_id = %s''',
            [sid, tag_id])
        return curs.fetchone()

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