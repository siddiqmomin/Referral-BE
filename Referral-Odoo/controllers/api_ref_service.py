from odoo import http
from odoo.http import request

class ServiceController(http.Controller):
    @http.route('/ref/services', type='json', auth='public', methods=['POST'], cors="*")
    def get_services(self):
        try:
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
            return service_list
        except Exception as e:
            return {
                'error': str(e)
            }

    @http.route('/ref/single_service', type='json', auth='public', methods=['POST'], cors="*")
    def single_service(self, **kwargs):
        try:
            slugs = kwargs.get('slug')
            service = request.env['service.service'].sudo().search([('slug', '=', slugs)], limit=1)

            if not service:
                return {
                    'error': 'Services not found for the provided slug'
                }

            component_list = []

            for component in service.components:
                component_info = {
                    'component': component.component,
                    'heading': component.heading if component.heading else "",
                    'normal_heading': component.normal_heading if component.normal_heading else "",
                    'sub_heading': component.sub_heading if component.sub_heading else "",
                    'description': component.description if component.description else "",
                    'element_count': component.element_count,
                    'align_element': component.align_element if component.align_element else "",
                    'image_size': int(component.image_size) if component.image_size else "",
                    'gap_top': component.gap_top,
                    'gap_bottom': component.gap_bottom,
                    'button_text': component.button_text if component.button_text else "",
                    'button_link': component.button_link if component.button_link else "",
                    'banner_horizontal_position': component.banner_horizontal_position if component.banner_horizontal_position else "",
                    'banner_horizontal_position_value': component.banner_horizontal_position_value if component.banner_horizontal_position_value else "",
                    'banner_vertical_position': component.banner_vertical_position if component.banner_vertical_position else "",
                    'banner_vertical_position_value': component.banner_vertical_position_value if component.banner_vertical_position_value else "",
                    'video': f"/web/image?model=service.service.components.line.components&id={component.id}&field=video" if component.video_type == 'video' and component.video else (component.video_url if component.video_type == 'link' else ""),
                    'video_url': component.video_url if component.video_url else "",
                    'video_type': component.video_type if component.video_type else "",
                    'video_size': int(component.video_size) if component.video_size else "",
                    'video_auto_play': component.video_auto_play,
                    'video_loop': component.video_loop,
                    'video_hide_controlls': component.video_hide_controlls,
                    'image': f"/web/image?model=service.service.components.line&id={component.id}&field=image" if component.image else "",
                    'image_alternate_text': component.image_alternate_text if component.image_alternate_text else "",
                    'is_mortgage_calculator': component.is_mortgage_calculator,
                    'is_downloadable': component.is_downloadable,
                    'background_image': f"/web/image?model=service.service.components.line&id={component.id}&field=background_image" if component.background_image else "",
                    'label':component.label if component.label else "",
                }

                content_data = []
                for single_content in component.content:
                    content = {
                        'heading': single_content.heading if single_content.heading else "",
                        'description': single_content.description if single_content.description else "",
                        'image': f"/web/image?model=service.service.content&id={single_content.id}&field=image" if single_content.image else "",
                        'image_alternate_text': single_content.image_alternate_text if single_content.image_alternate_text else "",
                        'icon': f"/web/image?model=service.service.content&id={single_content.id}&field=icon" if single_content.icon else "",
                        'icon_alternate_text': single_content.icon_alternate_text if single_content.icon_alternate_text else "",
                        'button_text': single_content.button_text if single_content.button_text else "",
                        'button_link': single_content.button_link if single_content.button_link else "",
                        'banner_horizontal_position': single_content.banner_horizontal_position,
                        'banner_horizontal_position_value': single_content.banner_horizontal_position_value,
                        'banner_vertical_position': single_content.banner_vertical_position,
                        'banner_vertical_position_value': single_content.banner_vertical_position_value
                    }

                    content_data.append(content)

                component_info['content'] = content_data
                component_list.append(component_info)

            return {
                'id': service.id,
                'slug': service.slug,
                'service_image': f"/web/image?model=service.service&id={service.id}&field=service_image" if service.service_image else "",
                'description': service.description if service.description else "",
                'prize_names':service.range_id.prize_names if service.range_id.prize_names else "",
                # 'commission_percentage':service.range_id.commission_percentage if service.range_id.commission_percentage else "",
                'commission_amount':service.commission_amount if service.commission_amount else "",
                'components': component_list
            }
        except Exception as e:
            return {
                'error': str(e)
            }



    @http.route('/ref/single_blog', type='json', auth='public', methods=['POST'], cors="*")
    def single_blog(self, **kwargs):
        try:
            slugs = kwargs.get('slug')
            service = request.env['blog.refferal.data'].sudo().search([('name', '=', slugs)], limit=1)

            if not service:
                return {
                    'error': 'Blog not found for the provided slug'
                }

            component_list = []

            for component in service.components:
                component_info = {
                    'component': component.component,
                    'heading': component.heading if component.heading else "",
                    'normal_heading': component.normal_heading if component.normal_heading else "",
                    'sub_heading': component.sub_heading if component.sub_heading else "",
                    'description': component.description if component.description else "",
                    'element_count': component.element_count,
                    'align_element': component.align_element if component.align_element else "",
                    'image_size': int(component.image_size) if component.image_size else "",
                    'gap_top': component.gap_top,
                    'gap_bottom': component.gap_bottom,
                    'button_text': component.button_text if component.button_text else "",
                    'button_link': component.button_link if component.button_link else "",
                    'banner_horizontal_position': component.banner_horizontal_position if component.banner_horizontal_position else "",
                    'banner_horizontal_position_value': component.banner_horizontal_position_value if component.banner_horizontal_position_value else "",
                    'banner_vertical_position': component.banner_vertical_position if component.banner_vertical_position else "",
                    'banner_vertical_position_value': component.banner_vertical_position_value if component.banner_vertical_position_value else "",
                    'video': f"/web/image?model=blog.refferal.components.line.components&id={component.id}&field=video" if component.video_type == 'video' and component.video else (component.video_url if component.video_type == 'link' else ""),
                    'video_url': component.video_url if component.video_url else "",
                    'video_type': component.video_type if component.video_type else "",
                    'video_size': int(component.video_size) if component.video_size else "",
                    'video_auto_play': component.video_auto_play,
                    'video_loop': component.video_loop,
                    'video_hide_controlls': component.video_hide_controlls,
                    'image': f"/web/image?model=blog.refferal.components.line&id={component.id}&field=image" if component.image else "",
                    'image_alternate_text': component.image_alternate_text if component.image_alternate_text else "",
                    'is_mortgage_calculator': component.is_mortgage_calculator,
                    'is_downloadable': component.is_downloadable,
                    'background_image': f"/web/image?model=blog.refferal.components.line&id={component.id}&field=background_image" if component.background_image else "",
                    'label':component.label if component.label else "",
                }

                content_data = []
                for single_content in component.content:
                    content = {
                        'heading': single_content.heading if single_content.heading else "",
                        'description': single_content.description if single_content.description else "",
                        'image': f"/web/image?model=blog.refferal.content&id={single_content.id}&field=image" if single_content.image else "",
                        'image_alternate_text': single_content.image_alternate_text if single_content.image_alternate_text else "",
                        'icon': f"/web/image?model=blog.refferal.content&id={single_content.id}&field=icon" if single_content.icon else "",
                        'icon_alternate_text': single_content.icon_alternate_text if single_content.icon_alternate_text else "",
                        'button_text': single_content.button_text if single_content.button_text else "",
                        'button_link': single_content.button_link if single_content.button_link else "",
                        'banner_horizontal_position': single_content.banner_horizontal_position,
                        'banner_horizontal_position_value': single_content.banner_horizontal_position_value,
                        'banner_vertical_position': single_content.banner_vertical_position,
                        'banner_vertical_position_value': single_content.banner_vertical_position_value
                    }

                    content_data.append(content)

                component_info['content'] = content_data
                component_list.append(component_info)

            return {
                'id': service.id,
                # 'slug': service.slug,
                'service_image': f"/web/image?model=blog.subheading&id={service.name.id}&field=image" if service.name.image else "",
                'description': service.description if service.description else "",
                # 'prize_names':service.range_id.prize_names if service.range_id.prize_names else "",
              
                # 'commission_amount':service.commission_amount if service.commission_amount else "",
                'components': component_list
            }
        except Exception as e:
            return {
                'error': str(e)
            }
