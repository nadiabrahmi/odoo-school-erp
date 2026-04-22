from odoo import models, fields, api


class inscriptionsNiveau(models.Model):
    _name = 'inscriptions.niveau'
    _rec_name = 'niv_name'

    niv_name = fields.Char('Nom', required=True)
    classes_ids = fields.One2many(comodel_name='inscriptions.classe', inverse_name='niveau_id')
    employees_ids = fields.One2many(comodel_name='hr.employee', inverse_name='niveau_id')
    groupes_ids = fields.One2many(comodel_name='inscriptions.groupe', inverse_name='niveau_id')
    num_classes = fields.Integer('Nombre de classes', compute='get_number_classes')
    num_employee = fields.Integer('Nombre d\'employées', compute='get_number_employees')
    num_groupes = fields.Integer('Nombre de groupes', compute='get_number_groupes')

    def get_number_classes(self):
        self.num_classes = len(self.classes_ids)

    def get_number_employees(self):
        self.num_employee = len(self.employees_ids)

    def get_number_groupes(self):
        self.num_groupes = len(self.groupes_ids)

    @api.multi
    def open_classes(self):
        return {
            'name': 'Classes',
            'domain': [('niveau_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.classe',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }

    @api.multi
    def open_enseigant(self):
        return {
            'name': 'Enseignants',
            'domain': [('job_title', '=', 'Enseignant'), ('niveau_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'hr.employee',
            'view_id': False,
            'view_mode': 'kanban,tree,form',
            'type': 'ir.actions.act_window',
        }

    @api.multi
    def open_matieres(self):
        return {
            'name': 'Matières',
            'domain': [('niveau_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.matieres',
            'view_id': False,
            'view_mode': 'tree,form',
            'type': 'ir.actions.act_window',
        }


class EmployeesInherit(models.Model):
    _inherit = 'hr.employee'

    niveau_id = fields.Many2one(comodel_name='inscriptions.niveau')
    matiere_id = fields.Many2one(comodel_name='inscriptions.matieres')
    groupes_ids = fields.Many2many(comodel_name='inscriptions.groupe',
                                   relation='groupe_empl_rel',
                                   column1='name',
                                   column2='gr_name')

    @api.onchange('niveau_id')
    def onchange_matiere_id(self):
        for fil in self:
            return {'domain': {'matiere_id': [('niveau_id', '=', fil.niveau_id.id)]}}
