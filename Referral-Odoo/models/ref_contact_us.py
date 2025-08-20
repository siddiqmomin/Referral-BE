from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ContactUs(models.Model):
    _name = "reference.contactus.record"
    _description = "Contact Us page"
    _rec_name = "title"

    title = fields.Char(required=True)
    description = fields.Text()
    form_image = fields.Binary()
    banner = fields.Binary()
    banner_image_mobile = fields.Binary()
    banner_alternate_text = fields.Char(string="Alternate text for banner")
    location_url = fields.Char()
    location = fields.Char()
    phone = fields.Char()
    email = fields.Char()
    open_close_hour = fields.Char()
    sub_heading = fields.Char()
    sub_heading_description = fields.Text()

    @api.constrains('banner', 'banner_alternate_text')
    def _check_banner_alternate_text(self):
        for record in self:
            if record.banner and not record.banner_alternate_text:
                raise ValidationError("Alternate text for the banner is required when an banner is added.")
        
        


class ContactForm(models.Model):
    _name = "reference.contactus"
    _description = "Contact form for Home page"
    _order = "create_date desc"
    _rec_name = "name"

    name = fields.Char(String ="Name")
    last_name = fields.Char(string="Last Name")
    phone = fields.Char(string="Phone Number")
    email = fields.Char(string="Email Address")
    country_code = fields.Char(string="Country Code")
    message = fields.Char(size=1000)
    contacted_the_customer = fields.Boolean(default=False)
    reply_given = fields.Char()
    reply_given_by = fields.Char()
