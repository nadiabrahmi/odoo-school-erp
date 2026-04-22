from dateutil.relativedelta import relativedelta

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class inscriptionsAnneeScolaire(models.Model):
    _name = 'inscriptions.anneescolaire'
    _rec_name = 'annee'

    @api.depends('gains', 'depenses')
    def get_chiffre(self):
        res = self.gains - self.depenses
        self.chiffre = res

    annee = fields.Char('Année scolaire', required=True)
    inscriptions_ids = fields.One2many(comodel_name='inscriptions.inscription', inverse_name='annee_scolaire_id')
    semestres_ids = fields.One2many(comodel_name='inscriptions.semsetre', inverse_name='annee_id')
    currency_id = fields.Many2one('res.currency', string='Currency',
                                  default=lambda self: self.env.user.company_id.currency_id)
    num_inscriptions = fields.Integer('Nombre des élèves', compute='get_number_inscriptions')
    current = fields.Boolean('Année courante', help="Année courante")
    date_start = fields.Date('Date Début', required=True,
                             help='Date Début de l\'année scolaire')
    date_stop = fields.Date('Date Fin', required=True,
                            help='Date Fin de l\'année scolaire')
    month_ids = fields.One2many('inscriptions.mois', 'year_id', 'List des mois')
    description = fields.Text('Description')

    # calculer nombre d'inscriptions par année
    def get_number_inscriptions(self):
        self.num_inscriptions = len(self.inscriptions_ids)

    # contraintes sur la date début et date de fin d'une année scolaire
    @api.constrains('date_start', 'date_stop')
    def check_Dates(self):
        diff = 0
        duree = 0
        if self.date_stop and self.date_start:
            if self.date_stop > self.date_start:
                diff = self.date_stop - self.date_start
                duree = diff.days/30
                if duree > 12:
                    raise ValidationError('Changez Date de fin ! vous pouvez pas enseigez plus que 10 mois')
            else:
                raise ValidationError('Date de fin ne peut pas etre inferieur à la date de début')

    # générer les mois d'une année
    @api.one
    def generate_academicmonth(self):
        interval = 1
        month_obj = self.env['inscriptions.mois']
        for data in self:
            ds = data.date_start
            while ds < data.date_stop:
                de = ds + relativedelta(months=interval, days=-1)
                if de > data.date_stop:
                    de = data.date_stop
                month_obj.create({
                    'name': ds.strftime('%B'),
                    'code': ds.strftime('%m/%Y'),
                    'date_start': ds.strftime('%Y-%m-%d'),
                    'date_stop': de.strftime('%Y-%m-%d'),
                    'year_id': data.id,
                })
                ds = ds + relativedelta(months=interval)
        return True

    # contraint sur anné scolaire en cours
    @api.constrains('current')
    def check_current_year(self):
        check_year = self.search([('current', '=', True)])
        if len(check_year.ids) >= 2:
            raise ValidationError('''Erreur! vous pouvez pas définir deux année courante!''')

    # ouvrir les inscriptions d'une anné
    @api.multi
    def open_inscriptions(self):
        return {
            'name': 'Inscriptions',
            'domain': [('annee_scolaire_id', '=', self.id)],
            'view_type': 'form',
            'res_model': 'inscriptions.inscription',
            'view_id': False,
            'view_mode': 'kanban,tree,form',
            'type': 'ir.actions.act_window',
            'context': '{"search_default_group_by_class" : True,}',
        }


class inscriptionsMonth(models.Model):
    _name = 'inscriptions.mois'
    _rec_name = 'name'

    name = fields.Char('Nom', required=True, help='mois')
    code = fields.Char('Code', required=True, help='Code')
    date_start = fields.Date('Date début', required=True)
    date_stop = fields.Date('Date fin', required=True)
    year_id = fields.Many2one('inscriptions.anneescolaire', 'Année scolaire', required=True,)
    description = fields.Text('Description')

    # contraintes sur les date du mois
    @api.constrains('date_start', 'date_stop')
    def _check_duration(self):
        '''Method to check duration of date'''
        if (self.date_stop and self.date_start and
                self.date_stop < self.date_start):
            raise ValidationError(''' Date de fin invalide!''')

    @api.constrains('year_id', 'date_start', 'date_stop')
    def _check_year_limit(self):
        '''Method to check year limit'''
        if self.year_id and self.date_start and self.date_stop:
            if (self.year_id.date_stop < self.date_stop or
                    self.year_id.date_stop < self.date_start or
                    self.year_id.date_start > self.date_start or
                    self.year_id.date_start > self.date_stop):
                raise ValidationError('''Mois invalide !''')

    @api.constrains('date_start', 'date_stop')
    def check_months(self):
        for old_month in self.search([('id', 'not in', self.ids)]):
            # Check start date should be less than stop date
            if old_month.date_start <= \
                    self.date_start <= old_month.date_stop \
                    or old_month.date_start <= \
                    self.date_stop <= old_month.date_stop:
                raise ValidationError('''Erreur! Résseyez''')


class inscriptionsSemestre(models.Model):
    _name = 'inscriptions.semsetre'
    _rec_name = 'name'

    name = fields.Char('Nom', required=True)
    code = fields.Integer('Code')
    annee_id = fields.Many2one(comodel_name='inscriptions.anneescolaire')