use std::env;
use std::process;

fn contar_primos(limite: usize) -> usize {
    if limite < 2 {
        return 0;
    }

    let mut es_primo = vec![1_u8; limite + 1];
    es_primo[0] = 0;
    es_primo[1] = 0;

    let mut primo = 2_usize;
    while primo <= limite / primo {
        if es_primo[primo] != 0 {
            let mut multiplo = primo * primo;
            while multiplo <= limite {
                es_primo[multiplo] = 0;
                multiplo += primo;
            }
        }
        primo += 1;
    }

    let mut cantidad = 0_usize;
    for numero in 2..=limite {
        if es_primo[numero] != 0 {
            cantidad += 1;
        }
    }
    cantidad
}

fn main() {
    let mut argumentos = env::args().skip(1);
    let Some(argumento) = argumentos.next() else {
        eprintln!("Uso: sieve_benchmark <limite>");
        process::exit(2);
    };

    if argumentos.next().is_some() {
        eprintln!("Se esperaba un solo límite.");
        process::exit(2);
    }

    let limite = match argumento.parse::<usize>() {
        Ok(valor) => valor,
        Err(_) => {
            eprintln!("El límite debe ser un entero no negativo.");
            process::exit(2);
        }
    };

    println!("RESULT={}", contar_primos(limite));
}
