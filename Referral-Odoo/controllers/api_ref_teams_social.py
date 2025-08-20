from odoo import http
from odoo.http import request

class RefTeamsController(http.Controller):

    @http.route('/api/ref/team_members', type='json', auth='public', methods=['POST'], cors="*")
    def get_team_members(self):
        team_members = request.env['ref.teams.memberes'].sudo().search([])
        result = []
        for member in team_members:
            social_media_accounts = []
            for account in member.social_media_ids:
                social_media_accounts.append({
                        'title': account.social_media.title ,
                        'icon':  f"/web/image?model=ref.teams.socialmedia&id={account.social_media.id}&field=icon" if account.social_media.icon else "",
                        'link': account.link,
                })

            result.append({
                'name': member.name  if member.name else "",
                'designation': member.designation if member.designation else "",
                'description': member.description if member.description else "",
                'image': f"/web/image?model=ref.teams.memberes&id={member.id}&field=image" if member.image else "",
                'alter_image_text': member.alter_image_text if member.alter_image_text else "",
                'social_media_accounts': social_media_accounts,
            })
        
        return  result
