@echo off
chcp 65001 > nul
REM ============================================================
REM  Demo de la presentacion. Cada paso espera una tecla.
REM  Uso: doble clic en demo.bat, o escribir  demo  en la terminal
REM ============================================================

call :paso "1. FASE 1 - Tokens" "python main.py tests/demo_fases.txt --tokens"
call :paso "2. FASES 2 y 3 - AST, AST decorado y tabla de simbolos" "python main.py tests/demo_fases.txt --ast"
call :paso "3. FASE 4A - Cuadruplos" "python main.py tests/demo_fases.txt --cuadruplos"
call :paso "4. FASE 4B - MIPS" "python main.py tests/demo_fases.txt --asm"
call :paso "5. Ejecucion en MARS" "java -jar Mars4_5.jar nc tests/demo_fases.asm"

call :paso "6. CASO DE EXITO COMPLETO - compilar" "python main.py tests/caso_completo.txt"
call :paso "7. CASO DE EXITO COMPLETO - ejecutar en MARS" "java -jar Mars4_5.jar nc tests/caso_completo.asm"

call :paso "8. ERROR LEXICO" "python main.py tests/error_lexico.txt"
call :paso "9. ERROR SINTACTICO (varios en una corrida)" "python main.py tests/error_sintactico.txt"
call :paso "10. ERROR SEMANTICO (las 6 verificaciones)" "python main.py tests/error_semantico.txt"

python main.py tests/caso_error_division.txt > nul
python main.py tests/caso_error_recursion.txt > nul
python main.py tests/caso_error_sin_return.txt > nul
call :paso "11. ERROR DE EJECUCION - division entre cero" "java -jar Mars4_5.jar nc tests/caso_error_division.asm"
call :paso "12. ERROR DE EJECUCION - recursion infinita" "java -jar Mars4_5.jar nc tests/caso_error_recursion.asm"
call :paso "13. ERROR DE EJECUCION - funcion sin return" "java -jar Mars4_5.jar nc tests/caso_error_sin_return.asm"

echo.
echo ===== FIN DE LA DEMO =====
pause
goto :eof

:paso
cls
echo ============================================================
echo  %~1
echo  ^> %~2
echo ============================================================
%~2
echo.
pause
goto :eof
