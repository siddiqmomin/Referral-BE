from odoo import http
from odoo.http import request

class AboutUsAPI(http.Controller):

    @http.route('/api/ref/aboutus/all', type='json', auth='public', methods=['POST'], cors="*")
    def get_all_aboutus_data(self):


        aboutus_record = request.env.ref('Referral-Odoo.default_ref_about_us').sudo()
        aboutus_data = {
            'heading': aboutus_record.heading or "",
            'description': aboutus_record.description or "",
            'banner_image': f"/web/image?model=ref.aboutus&id={aboutus_record.id}&field=banner_image" if aboutus_record.banner_image else "",
            'banner_image_alt_text': aboutus_record.banner_image_alt_text or "",
            'button_link': aboutus_record.button_link or "",
            'button_text': aboutus_record.button_text or "",
            
            
        }

        aboutus_content_records = request.env['ref.aboutus_content'].sudo().search([])
        
        faq_records = request.env.ref('Referral-Odoo.default_ref_about_us_faq').sudo()
        result=[]
        if faq_records:
            result = {
                'Heading': faq_records.heading or False,   
                'items': [
                    {
                        'question': item.question or False, 
                        'answer':item.answer or False,
                           
                    }
                    for item in faq_records.faq_lines  
                ]
            }
                   
        all_content_data = []
        for aboutus_content_record in aboutus_content_records:

            content_data = []
            for content in aboutus_content_record.content_ids:
                content_data.append({
                    'image': f"/web/image?model=ref.aboutus_multicontent&id={content.id}&field=image" if content.image else "",
                    'alt_text': content.alt_text or "",
                })
            

            multi_content_data = []
            for multi_content in aboutus_content_record.muti_content_id:
                multi_content_data.append({
                    'value': multi_content.value or "",
                    'text': multi_content.text or "",
                    'heading': multi_content.heading or "",
                    'description': multi_content.description or "",
                    'alt_text': multi_content.alt_text or "",
                    'image': f"/web/image?model=ref.aboutus_multicontent_field&id={multi_content.id}&field=image" if multi_content.image else "",
                      
                    
                    
                })

            aboutus_content_data = {
                'label': aboutus_content_record.label or "",
                'heading': aboutus_content_record.heading or "",
                'description': aboutus_content_record.description or "",
                'button_text': aboutus_content_record.button_text or "",
                'button_link': aboutus_content_record.button_link or "",
                # 'icon_image': f"/web/image?model=ref.aboutus_content&id={aboutus_content_record.id}&field=icon_image" if aboutus_content_record.icon_image else "",
                # 'icon_image_alt_text': aboutus_content_record.icon_image_alt_text or "",
                # 'contact_heading': aboutus_content_record.contact_heading or "",
                # 'contact_number': aboutus_content_record.contact_number or "",
                # 'content_ids': content_data,
                'muti_content_id': multi_content_data,
                 
            }

            all_content_data.append(aboutus_content_data)

        aboutus_features_record = request.env.ref('Referral-Odoo.default_ref_about_us_features').sudo()
        
        features_data = {
            'title': aboutus_features_record.title or "",
            'label': aboutus_features_record.label or "",
            'heading': aboutus_features_record.heading or "",
            'content': []
        }

        for content in aboutus_features_record.content_ids:
            features_data['content'].append({
                'cart_num': content.cart_num or"",
                'label': content.label or "",
                'heading': content.heading or "",
                'description': content.description or "",
                'image': f"/web/image?model=ref.aboutus_features_content&id={content.id}&field=image" if content.image else "",
            })

        aboutus_services_record = request.env.ref('Referral-Odoo.default_ref_about_us_service').sudo()
        
        services = request.env['service.service'].sudo().search([])
        service_list = []

        for service in services:
                service_list.append({
                    'id': service.id,
                    'name': service.name,
                    'slug': service.slug,
                    'service_image': f"/web/image?model=service.service&id={service.id}&field=service_image" if service.service_image else "",
                    'description': service.description if service.description else ""
                })

        services_data = {
            'heading': aboutus_services_record.heading or "",
            'description': aboutus_services_record.description or "",
            'image': f"/web/image?model=ref.aboutus_services&id={aboutus_services_record.id}&field=image" if content.image else "",
            'button_text':aboutus_services_record.button_text or "",
            'button_link':aboutus_services_record.button_link or "",
            'services': service_list
        }

        # content_list = []
        # for main_record in request.env['ref.aboutus_repeat_main'].sudo().search([]):
        #     for content in main_record.content_ids:
        #         content_list.append({
        #             'image': f"/web/image?model=ref.aboutus_repeat&id={content.id}&field=image" if content.image else "",
        #             'alt_text': content.alt_text or "",
        #             'heading': content.heading or "",
        #             'description': content.description or ""
        #         })
        content_list_records = request.env.ref('Referral-Odoo.default_ref_about_us_mission').sudo()
        results=[]
        if content_list_records:
            results = {
                'title': content_list_records.title or False,   
                'items': [
                    {
                    'image': f"/web/image?model=ref.aboutus_repeat&id={item.id}&field=image" if item.image else "",
                       'alt_text': item.alt_text or "",
                      'heading': item.heading or "",
                      'description': item.description or ""
                           
                    }
                    for item in content_list_records.content_ids  
                ]
            }

       
         
        return {
            'header': aboutus_data,
            'header_banner': all_content_data,
            'features': features_data,
            'service_section':services_data,
            'mission':results,
            'faq':result,

        }



