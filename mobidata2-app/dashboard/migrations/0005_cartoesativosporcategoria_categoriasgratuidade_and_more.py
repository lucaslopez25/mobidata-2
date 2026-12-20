# Generated manually following the project's managed = False model convention

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('dashboard', '0004_arcondicionadostco_comparativofrotastco_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='CartoesAtivosPorCategoria',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ano', models.IntegerField(blank=True, null=True)),
                ('categoria', models.CharField(blank=True, max_length=100, null=True)),
                ('quantidade', models.IntegerField(blank=True, null=True)),
            ],
            options={
                'db_table': 'cartoes_ativos_por_categoria',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='CategoriasGratuidade',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ano', models.IntegerField(blank=True, null=True)),
                ('categoria', models.CharField(blank=True, max_length=100, null=True)),
                ('quantidade', models.BigIntegerField(blank=True, null=True)),
            ],
            options={
                'db_table': 'categorias_gratuidade',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='DomingoEMeia',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ano', models.IntegerField(blank=True, null=True)),
                ('mes', models.IntegerField(blank=True, null=True)),
                ('demanda', models.BigIntegerField(blank=True, null=True)),
                ('pct_demanda_total', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True)),
            ],
            options={
                'db_table': 'domingo_e_meia',
                'managed': False,
            },
        ),
        migrations.CreateModel(
            name='EvolucaoOfertaStco',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ano', models.IntegerField(blank=True, null=True)),
                ('viagens', models.DecimalField(blank=True, decimal_places=1, max_digits=10, null=True)),
                ('pct_incremento_viagens', models.IntegerField(blank=True, null=True)),
                ('quilometragem', models.DecimalField(blank=True, decimal_places=2, max_digits=15, null=True)),
                ('pct_incremento_quilometragem', models.IntegerField(blank=True, null=True)),
            ],
            options={
                'db_table': 'evolucao_oferta_stco',
                'managed': False,
            },
        ),
    ]
