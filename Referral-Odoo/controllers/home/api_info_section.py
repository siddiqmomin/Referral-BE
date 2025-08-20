from odoo import http
from odoo.http import request
from odoo import models, fields

class HomeController(http.Controller):
    @http.route('/ref/info_section_data', type='json', auth='public', methods=['POST'], cors="*")
    def get_info_section_data(self, **kwargs):
        try:
            records = request.env['reference.home.info.section'].sudo().search([])
            data = []

            for rec in records:
                records_data = {
                    'slogan':rec.slogan if rec.slogan else "",
                    'id': rec.id,
                    'heading': rec.heading,
                    'subheading': rec.subheading,
                    'paragraph': rec.paragraph,
                    'image_position': rec.image_position,
                    'image': f"/web/image?model=reference.home.info.section&id={rec.id}&field=image" if rec.image else "",
                }
                data.append(records_data)

            return data 
        except Exception as e:
            return {"error": str(e)}


    @http.route('/ref/social_media', type='json', auth='public', methods=['POST'], cors="*")
    def get_social_media(self, **kwargs):
        try:
            records = request.env['reference.home.social'].sudo().search([])
            data = []

            for rec in records:
                records_data = {
                    'id': rec.id,
                    'link': rec.link,
                    'name': rec.name,
                    'icon': f"/web/image?model=reference.home.social&id={rec.id}&field=icon" if rec.icon else "",
                }
                data.append(records_data)

            return data 
        except Exception as e:
            return {"error": str(e)}


    @http.route('/ref/home_counter', type='json', auth='public', methods=['POST'], cors="*")
    def get_home_counter(self, **kwargs):
        try:
            records = request.env['reference.home.counters'].sudo().search([])
            data = []

            for rec in records:
                records_data = {
                    'id': rec.id,
                    'count': rec.count,
                    'title': rec.title,
                    'count_for': rec.count_for,
                }
                data.append(records_data)

            return data 
        except Exception as e:
            return {"error": str(e)}