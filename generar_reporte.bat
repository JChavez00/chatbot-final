@echo off
echo Generando reporte de ventas, por favor espera...

python -m analytics.generate_report

echo.
echo ¡Listo! El reporte 'reporte_ventas.csv' ha sido generado.

pause