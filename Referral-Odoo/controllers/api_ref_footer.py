from odoo import http
from odoo.http import request

class AboutUsAPI(http.Controller):

    @http.route('/api/ref/footer/all', type='json', auth='public', methods=['POST'], cors="*")
    def get_all_footer_data(self):
        
        footer_record = request.env.ref('Referral-Odoo.default_ref_footer_datas').sudo()

        footer_data = {
            'heading': footer_record.heading or "",
            'description': footer_record.description or "",
            'contact_heading': footer_record.contact_heading or "",
            'link_heading': {
                'heading': footer_record.link_heading or "",
                'content_data': []   
            }
        }

        
        footer_records = request.env['ref.homepage.footer'].sudo().search([])

        for footer_record in footer_records:
         
            for section in footer_record.section:
                footer_data['link_heading']['content_data'].append({
                    'text': section.text or "",
                    'link': section.link or "",
                })

     
        referral_comapany_id = request.env['ir.config_parameter'].sudo().get_param('referral_comapany_id')
        comapany_id = int(referral_comapany_id)
        company_instance = request.env['res.company'].sudo().browse(comapany_id)

        
        company_data = {
            'name': company_instance.name or "",
            'website': company_instance.website or "",
           
            'logo_image':f"/web/image?model=ref.homepage.footer&id={footer_record.id}&field=company_logo" if footer_record.company_logo else "",
            
            'country': company_instance.country_id.name if company_instance.country_id else "",
            
            
        }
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
       
        return {
            "footer_data": footer_data,
            "company_details": company_data,
            "social_media": social_media
        }
        
        
        
    @http.route('/api/home/blog', type='json', auth="public", methods=['POST'], csrf=False)
    def get_blog_subheading_by_slug(self, **kwargs):
        
        slug = kwargs.get('slug')

         
        if slug:
            
            subheading = request.env['blog.subheading'].search([('slug', '=', slug)], limit=1)

            if subheading:
                heading = subheading.heading_id    

                result = {
                    'heading': {
                        'name': heading.name,
                        'subheading': [
                            {
                                'id': subheading.id,
                                'name': subheading.name,
                                'slug': subheading.slug,
                                'date': subheading.date,
                                'categories':subheading.categories,
                                'descriprion':subheading.description,
                                'image': f"/web/image?model=blog.subheading&id={subheading.id}&field=image" if subheading.image else "",
                            }
                        ]
                    }
                }
                return result
            else:
                
                return {'error': 'Subheading not found for the given slug'}

        
        else:
            headings = request.env['blog.heading'].search([])   
            result = {
                'headings': [
                    {
                        'name': heading.name,
                        'subheading': [
                            {
                                'id': subheading.id,
                                'name': subheading.name,
                                'slug': subheading.slug,
                                'date': subheading.date,
                                'categories':subheading.categories.name,
                                'descriprion':subheading.description,
                               'image': f"/web/image?model=blog.subheading&id={subheading.id}&field=image" if subheading.image else "",
                            }
                            for subheading in heading.section
                        ]
                    }
                    for heading in headings
                ]
            }
            return result
