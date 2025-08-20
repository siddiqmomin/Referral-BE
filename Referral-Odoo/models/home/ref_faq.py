from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Faq(models.Model):
    _name = 'ref.faq'
    _description = 'FAQ'

    heading = fields.Char(string='Heading')
    subheading = fields.Char(string='Subheading')
    slogan = fields.Char(string='Slogan')
    image = fields.Binary(string='Image')
    faq_lines = fields.One2many('ref.faq.line', 'faq_id', string='FAQ Lines')

class FaqLine(models.Model):
    _name = 'ref.faq.line'
    _description = 'FAQ Line'

    question = fields.Char(string='Question')
    answer = fields.Text(string='Answer')
    faq_id = fields.Many2one('ref.faq', string='FAQ')


class Ref_Testimonials_heading(models.Model):
    _name = "ref.homepage.testimonial.heading"
    _description = " Refferal Testimonials for Home page"
    _rec_name = "heading"

    heading = fields.Char()
    is_active = fields.Boolean(default=True)
    test_lines = fields.One2many('ref.homepage.testimonial', 'heading_id', string='testimonials Lines')

class Ref_Testimonials(models.Model):
    _name = "ref.homepage.testimonial"
    _description = " Refferal Testimonials for Home page"
    _rec_name = "name_of_reviewer"

    name_of_reviewer = fields.Char(required=True)
    heading_id = fields.Many2one('ref.homepage.testimonial.heading', string='heading')
    social_media_link = fields.Char()
    social_media_icon = fields.Binary()
    social_media_icon_alternate_text = fields.Char(string="Alternate text for social media icon")
    review = fields.Char(required=True)
    star_rating = fields.Selection([('0', '0'), ('1', '1'), ('2', '2'), ('3', '3'), ('4', '4'), ('5', '5')], required=True)

    @api.constrains('social_media_icon', 'social_media_icon_alternate_text')
    def _check_social_media_icon_alternate_text(self):
        for record in self:
            if record.social_media_icon and not record.social_media_icon_alternate_text:
                raise ValidationError("Alternate text for the Social media icon is required when an image is added.")


