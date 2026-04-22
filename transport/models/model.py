from odoo import api, fields, models


class TransportModel(models.Model):
    _name = 'transport.modele'
    _description = 'Model du bus'
    _order = 'name asc'

    name = fields.Char('Nom du Model', required=True)
    brand_id = fields.Many2one('transport.modele.brand', required=True, help='Marque du bus')
    image = fields.Binary(related='brand_id.image', string="Logo", readonly=False)

    # définir nom de l'enregistrement
    @api.multi
    @api.depends('name', 'brand_id')
    def name_get(self):
        res = []
        for record in self:
            name = record.name
            if record.brand_id.name:
                name = record.brand_id.name + '/' + name
            res.append((record.id, name))
        return res


class TransportModelBrand(models.Model):
    _name = 'transport.modele.brand'
    _description = 'Marque de la véhicule'
    _order = 'name asc'

    name = fields.Char('Nom', required=True)
    image = fields.Binary("Logo", attachment=True)