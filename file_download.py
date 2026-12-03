'''
Helper function(s) to download existing files
'''
import cs304dbi as dbi

def get_file_info(conn, sid, file_id):
    '''Returns the file uploaded(if any) given the user and the file_id'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select file_attachment.storage_key, file_attachment.original_filename, 
                file_attachment.content_type
            from file_attachment
                inner join input using (input_id)
            where file_attachment.file_id=%s and
                input.sid=%s''',
            [file_id, sid])
        return curs.fetchone()