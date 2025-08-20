from odoo import http
from odoo.http import request
from odoo import models, fields

class PartnerController(http.Controller):
    @http.route('/ref/banner_datas', type='json', auth='public', methods=['POST'], cors="*")
    def get_banner_data(self, **kwargs):
         
        banner_groups = request.env.ref('Referral-Odoo.banner_groups_us_record', raise_if_not_found=False)

        
        if not banner_groups:
            return {"error": "Banner groups record not found"}

        
        data = []
        for group in banner_groups:
            group_data = {
                'banners': [],
            }

            banners = group.banner_ids
            for banner in banners:
                banner_data = {
                    'slogan': banner.slogan or "",
                    'title': banner.title,
                    'subtitle': banner.subtitle,
                    'image': f"/web/image?model=banner.banners&id={banner.id}&field=image" if banner.image else "",
                    "button_text": banner.button_text,
                    "button_link": banner.button_link,
                }
                group_data['banners'].append(banner_data)

            data.append(group_data)

        return data

    @http.route('/ref/header_menu_data', type='json', auth='public', methods=['POST'], cors="*")
    def get_header_menu_data(self, **kwargs):
         
        header_menus = request.env['ref.headermenu'].sudo().search([('is_active', '=', True)])
        referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
        comapany_id = int(referral_comapany_id)
        company_instance = request.env['res.company'].sudo().browse(comapany_id)
        footer_record = request.env.ref('Referral-Odoo.default_ref_footer_datas').sudo()
        
        social_media = {
             
            'twitter': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=twitter_logo" if footer_record.twitter_logo else "",
                'link': company_instance.social_twitter or ""  
            },
             'facebook': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=facebook_logo" if footer_record.facebook_logo else "",
                'link': company_instance.social_facebook or ""  
            },
            'instagram': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=instagram_logo" if footer_record.instagram_logo else "",
                'link': company_instance.social_instagram or ""   
            },
            'linkedin': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=linkedin_logo" if footer_record.linkedin_logo else "",
                'link': company_instance.social_linkedin or ""  
            },
            'phone': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=phone_logo" if footer_record.phone_logo else "",
                'link': company_instance.phone or ""   
            },
            'email': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=email_logo" if footer_record.email_logo else "",
                'link': company_instance.email or ""   
            },
            'address': {
                'logo': f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=address_logo" if footer_record.address_logo else "",
                 'link': footer_record.address or "", 
            }      
        }
        data = []
        for menu in header_menus:
            menu_data = {
                'title': menu.title,
                'link': menu.link,
                'is_button': menu.is_button,
                # 'button_link': menu.button_link,
                # 'button_text': menu.button_text,
                'is_active': menu.is_active,
                'sequence_number':menu.sequence_number,
                'submenus': [],
            }
       
            
             
            submenus = menu.submenu.filtered(lambda s: s.is_active)   
            for submenu in submenus:
                submenu_data = {
                    'title': submenu.title,
                    'link': submenu.link,
                    'slug': submenu.slug,
                    'is_active': submenu.is_active,
                }
                menu_data['submenus'].append(submenu_data)
            
            data.append(menu_data)
        
        return {"logo":f"/web/image?model=res.partner&id={company_instance.partner_id.id}&field=avatar_1024","social_media":social_media, "data":data}
 
 
 
  
    @http.route('/ref/home/why_choose', type='json', auth='public', methods=['POST'], cors="*")
    def get_why_choose(self, **kwargs):
        why_choose_record = request.env.ref('Referral-Odoo.why_choose_data_view').sudo()
        if why_choose_record:
            result = {
                'title': why_choose_record.title or False,   
                'items': [
                    {
                        'heading': item.heading or False,  
                        'image': f"/web/image?model=why.choose.item&id={item.id}&field=image" if item.image else "",     
                    }
                    for item in why_choose_record.items_ids  
                ]
            }
            return {
                
                "result": result
            }
        
    @http.route('/ref/home/about_us', type='json', auth='public', methods=['POST'], cors="*")
    def get_about_us(self, **kwargs):
        about_us_record = request.env.ref('Referral-Odoo.about_us_data_view').sudo()
        if about_us_record:
            result = {
                'title': about_us_record.title or False,   
                'items': [
                    {
                        'heading': item.heading or False,  
                        'image': f"/web/image?model=about.us.item&id={item.id}&field=image" if item.image else "", 
                        'subheading': item.subheading or False, 
                        'button_text': item.button_text or False, 
                        'button_link': item.button_link or False,   
                         
                    }
                    for item in about_us_record.items_ids  
                ]
            }
            return {
                
                "result": result
            }
         
    @http.route('/ref/home/your_growth', type='json', auth='public', methods=['POST'], cors="*")
    def get_your_growth(self, **kwargs):
        your_growth_record = request.env.ref('Referral-Odoo.ref_features_data_view').sudo()
        if your_growth_record:
            result = {
                'Heading': your_growth_record.title or False,   
                'items': [
                    {
                        'title': item.title or False, 
                        'image': f"/web/image?model=ref.features.growth&id={item.id}&field=image" if item.image else "", 
                        'description': item.description or False, 
                         
                    }
                    for item in your_growth_record.items_ids  
                ]
            }
            return {
                
                "result": result
            }     
            
    @http.route('/ref/home/how_it_work', type='json', auth='public', methods=['POST'], cors="*")
    def get_how_it_work(self, **kwargs):
        how_it_work_record = request.env.ref('Referral-Odoo.how_it_work_data_view').sudo()
        if how_it_work_record:
            result = {
                'Heading': how_it_work_record.heading or False,   
                'items': [
                    {
                        'title': item.title or False, 
                        'image': f"/web/image?model=how.it.work.item&id={item.id}&field=image" if item.image else "", 
                        'description': item.description or False, 
                        'number':item.number or False,
                        'description':item.description or False,
                         
                    }
                    for item in how_it_work_record.items_ids  
                ]
            }
            return {
                
                "result": result
            }             