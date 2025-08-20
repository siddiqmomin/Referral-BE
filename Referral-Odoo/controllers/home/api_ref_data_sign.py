from odoo import http
from odoo.http import request
from odoo.exceptions import UserError 

class CustomerLoginsController(http.Controller):

    @http.route('/ref/sign_login/data', type='json', auth='public', methods=['POST'], cors="*")
    def get_combined_data(self):
        try:
            partner = request.env.ref('Referral-Odoo.default_ref_sign_login_us')
            if not partner:
                raise UserError('No partner record found with the provided external ID.') 
            partner_data = {
                'heading': partner.heading if partner else "",
                'slogan': partner.slogan if partner else "",
                'description': partner.description if partner else "",
                'back_image': f"/web/image?model=ref.sign.data&id={partner.id}&field=back_image" if partner.back_image else "",
            }
            social_media_records = request.env['reference.home.social'].search([])
            social_media_data = []
            for rec in social_media_records:
                social_media_dict = {
                    'id': rec.id,
                    'link': rec.link,
                    'name': rec.name,
                    'icon': f"/web/image?model=reference.home.social&id={rec.id}&field=icon" if rec.icon else "",
                }
                social_media_data.append(social_media_dict)

            return {
                "partner_data": partner_data,
                "social_media_data": social_media_data,
            }
        except Exception as e:
            return {"error": str(e)}  



    # @http.route('/ref/sign_login/data', type='json', auth='public', methods=['POST'], cors="*")
    # def get_combined_data(self):
    #     try:
    #         partner = request.env.ref('Referral-Odoo.default_ref_sign_login_us')

    #         return {
    #             'heading': partner.heading if partner else "",
    #             'slogan': partner.slogan if partner else "",
    #             'description': partner.description if partner else "",
    #             'back_image': f"/web/image?model=ref.sign.data&id={partner.id}&field=back_image" if partner.back_image else "",
    #         }
         
    #     except Exception as e:
    #         return {"error": str(e)}    