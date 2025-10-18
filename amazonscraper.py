import requests
import zstandard as zstd
import json

def get_amazon_jobs(country_code= "IND", state= None, city = None, role = None, work_type = None, skills = None, limit = 50):

    # fetching from amazon api endpoint
    url = 'https://www.amazon.jobs/en/search.json'
    params = {
        "normalized_country_code[]": country_code,
        'offset': 0,
        'limit': limit
    }

    if city:
        params['city'] = city
    if role:
        params['search_query'] = role
    if work_type:
        params['job_schedule_type'] = work_type 

    headers = { 'Accept-Encoding' : 'identity'}      # to prevent zstdandard compression

    response = requests.get(url, params = params, headers = headers)

    if response.status_code != 200:
        print(f"Error fetching the amazon jobs due to error code: {response.status_code}")
        return []
    

    # exception ahndling
    try:
        data = response.json()
    except Exception:
        # decode
        decompressor = zstd.ZstdDecompressor()
        decoded = decompressor.decompress(response.content)
        data = json.loads(decoded)


    jobs = data.get("jobs", [])     # get data in "jobs"

    jobs_clean = []
    for job in jobs:
        jobs_clean.append({
            "title": job.get("title"),
            "location" : job.get("location"),
            "category": job.get("job_category"),
            "qualifications": job.get("basic_qualifications"),
            "preferred_skills": job.get("preferred_qualifications"),
            "posted_date": job.get("posted_date"),
            "apply_link": f"https://www.amazon.jobs{job.get('job_path')}" })
        
    if role:
        jobs_clean = [job for job in jobs_clean if role.lower() in (job['title'] or "").lower()] 

    return jobs_clean 

preferred_city = input("enter city: ")
preferred_role = input("enter job role:")
preferred_work_type = input("enter work type: ")

amazon_jobs = get_amazon_jobs(city = preferred_city, role = preferred_role ,work_type = preferred_work_type)

if not amazon_jobs:
    print("There are no jobs matching your selected criteria")

    
count = 1
for job in amazon_jobs:
    print(f"({count}) Title: {job['title']}\n")
    print(f"Location: {job['location']}\n")
    print(f"category: {job['category']}\n")
    print(f"Basic Qualifications: {job['qualifications']}\n")
    print(f"Required Skills: {job['preferred_skills']}\n")
    print(f"Job posted date: {job['posted_date']}\n")
    print(f"Application link: {job['apply_link']}\n\n")
    print("*" * 100, "\n\n")
    count += 1