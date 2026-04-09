program mi_primer_ejemplo
{
    int i, j, k;
    char c;
    float v[10];

    k = 1;
    do{
        for(i=1; i <= 10; i = i + 1)
        {
            printf("programa de ejemplo.");
            if(i == k)
            {
                j = i + 1;
                i = 3 * k + 2 / j;
            }
        }
    } while(k < 8);
}
