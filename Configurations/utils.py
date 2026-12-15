import os


def getCertFile(request):
    from django.http import HttpResponse
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    BASE_DIR  = os.path.join(BASE_DIR,'Configurations/sslcert/24D61B7FEC899D8EC6F23E29978B39B0.txt')

    print(BASE_DIR)

    try:

        with open(BASE_DIR, 'r') as file:
            response = HttpResponse(file, content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename=24D61B7FEC899D8EC6F23E29978B39B0.txt'
            return response

    except Exception as e: 
        print(e)
        return HttpResponse()
