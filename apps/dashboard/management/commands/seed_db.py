from datetime import date, timedelta
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.credits.models import LoanApplication, RepaymentSchedule
from apps.insurance.models import InsuranceProduct, Subscription
from apps.chat.models import Conversation, Message

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the database with demo data for COFINANCE CI'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        users = self._create_users()
        products = self._create_insurance_products()
        loans = self._create_loan_applications(users['clients'], users['agents'])
        self._create_repayment_schedules(loans)
        self._create_insurance_subscriptions(users['clients'], products)
        self._create_chat_conversations(users['clients'], users['agents'])

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))

    def _get_or_create_user(self, username, email, password, role, phone, region,
                            is_staff=False, is_superuser=False):
        user, created = User.objects.get_or_create(
            username=username,
            defaults=dict(
                email=email,
                role=role,
                phone=phone,
                region=region,
                is_staff=is_staff,
                is_superuser=is_superuser,
            ),
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(f'  Created {role.lower()}: {username} / {password}')
        else:
            self.stdout.write(f'  Already exists: {username}')
        return user

    def _create_users(self):
        admin = self._get_or_create_user(
            username='admin', email='admin@cofinance.ci',
            password='admin1234', role='ADMIN',
            phone='+2250100000000', region='Abidjan',
            is_staff=True, is_superuser=True,
        )

        agents = []
        for i in range(1, 4):
            agent = self._get_or_create_user(
                username=f'agent{i}', email=f'agent{i}@cofinance.ci',
                password='demo1234', role='AGENT',
                phone=f'+225010000000{i}',
                region=['Abidjan', 'Bouaké', 'Abidjan'][i - 1],
            )
            agents.append(agent)

        regions = ['Abidjan', 'Bouaké', 'Daloa', 'Yamoussoukro', 'San-Pédro',
                   'Korhogo', 'Man', 'Gagnoa', 'Bouaflé', 'Divo']
        clients = []
        for i in range(1, 11):
            client = self._get_or_create_user(
                username=f'client{i}', email=f'client{i}@cofinance.ci',
                password='demo1234', role='CLIENT',
                phone=f'+22501000000{i + 9:02d}', region=regions[i - 1],
            )
            clients.append(client)

        return {'admin': admin, 'agents': agents, 'clients': clients}

    def _create_insurance_products(self):
        products_data = [
            ('Assurance Vie Essentielle', 'Couverture vie de base avec capital décès de 500 000 FCFA.', Decimal('2500'), 'VIE', 365),
            ('Assurance Vie Premium', 'Couverture vie renforcée avec capital décès de 1 500 000 FCFA.', Decimal('5000'), 'VIE', 365),
            ('Décès & Invalidité Standard', 'Protection décès et invalidité permanente avec indemnité de 2 000 000 FCFA.', Decimal('10000'), 'DECES_INVALIDITE', 365),
            ('Décès & Invalidité Plus', 'Protection décès et invalidité avec indemnités journalières de 10 000 FCFA.', Decimal('15000'), 'DECES_INVALIDITE', 365),
            ('Toute Risque Max', 'Couverture complète vie, décès et invalidité jusqu\'à 5 000 000 FCFA.', Decimal('25000'), 'DECES_INVALIDITE', 365),
        ]
        products = []
        for name, desc, premium, cov, dur in products_data:
            p, created = InsuranceProduct.objects.get_or_create(
                name=name,
                defaults=dict(
                    description=desc, premium=premium,
                    coverage_type=cov, duration_days=dur,
                ),
            )
            products.append(p)
        self.stdout.write(f'  {len(products)} insurance products ready')
        return products

    def _create_loan_applications(self, clients, agents):
        if LoanApplication.objects.count() > 0:
            self.stdout.write('  Loan applications already exist, skipping')
            return LoanApplication.objects.all()

        purposes = [
            'Achat de matériel agricole',
            'Financement petit commerce',
            'Rénovation habitation',
            'Achat véhicule',
            'Frais de scolarité',
            'Création d\'entreprise',
            'Équipement boutique',
            'Frais médicaux',
            'Achat terrain',
            'Financement élevage',
            'Modernisation exploitation',
            'Fonds de roulement',
            'Achat moto taxi',
            'Construction maison',
            'Équipement salon de coiffure',
        ]
        statuses = [
            LoanApplication.Status.SUBMITTED,
            LoanApplication.Status.ANALYZING,
            LoanApplication.Status.APPROVED,
            LoanApplication.Status.DISBURSED,
            LoanApplication.Status.REJECTED,
        ] * 3

        amounts = [
            Decimal('150000'), Decimal('300000'), Decimal('75000'),
            Decimal('500000'), Decimal('120000'), Decimal('2000000'),
            Decimal('250000'), Decimal('180000'), Decimal('800000'),
            Decimal('350000'), Decimal('95000'), Decimal('600000'),
            Decimal('450000'), Decimal('1500000'), Decimal('100000'),
        ]

        loans = []
        for i in range(15):
            client = clients[i % 10]
            agent = agents[i % 3] if i > 4 else None
            status = statuses[i]
            loan = LoanApplication.objects.create(
                client=client,
                agent=agent if status in [LoanApplication.Status.ANALYZING, LoanApplication.Status.APPROVED, LoanApplication.Status.DISBURSED] else None,
                amount=amounts[i],
                purpose=purposes[i],
                status=status,
                eligibility_score=50 + (i * 3 % 40),
                submitted_at=date.today() - timedelta(days=i * 2),
            )
            loans.append(loan)
        self.stdout.write(f'  Created {len(loans)} loan applications')
        return loans

    def _create_repayment_schedules(self, loans):
        if RepaymentSchedule.objects.count() > 0:
            self.stdout.write('  Repayment schedules already exist, skipping')
            return
        count = 0
        for loan in loans:
            if loan.status in [LoanApplication.Status.APPROVED, LoanApplication.Status.DISBURSED]:
                for j in range(1, 7):
                    RepaymentSchedule.objects.create(
                        loan=loan,
                        installment_number=j,
                        due_date=date.today() + timedelta(days=30 * j),
                        amount_due=loan.amount / Decimal('6'),
                    )
                    count += 1
        self.stdout.write(f'  Created {count} repayment schedules')

    def _create_insurance_subscriptions(self, clients, products):
        if Subscription.objects.count() > 0:
            self.stdout.write('  Subscriptions already exist, skipping')
            return
        count = 0
        for i in range(8):
            client = clients[i % 10]
            product = products[i % 5]
            start = date.today() - timedelta(days=30 * (i % 3))
            end = start + timedelta(days=product.duration_days)
            Subscription.objects.create(
                client=client,
                product=product,
                start_date=start,
                end_date=end if end > date.today() else date.today() + timedelta(days=30),
                is_active=True,
            )
            count += 1
        self.stdout.write(f'  Created {count} subscriptions')

    def _create_chat_conversations(self, clients, agents):
        if Conversation.objects.count() > 0:
            self.stdout.write('  Conversations already exist, skipping')
            return
        messages_data = [
            ['Bonjour, j\'ai une question sur ma demande de crédit.', 'Bien sûr, je vous écoute.', 'Merci pour votre aide !'],
            ['Je n\'arrive pas à effectuer mon remboursement.', 'Je vais vérifier votre dossier.', 'Problème résolu, merci.'],
            ['Pouvez-vous m\'informer sur les assurances ?', 'Voici nos différentes formules disponibles.', 'Merci, je vais souscrire.'],
        ]
        for i in range(3):
            client = clients[i * 3]
            agent = agents[i % 3]
            conv = Conversation.objects.create(
                client=client, agent=agent, status='CLOSED',
            )
            for j, text in enumerate(messages_data[i]):
                sender = client if j % 2 == 0 else agent
                Message.objects.create(
                    conversation=conv,
                    sender=sender,
                    content=text,
                )
        self.stdout.write('  Created 3 conversations with messages')
