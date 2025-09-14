import re
import pandas as pd

def preprocess(data):
    # Regex for both 12h and 24h formats
    pattern = r'(\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}(?:\s?(?:am|pm|AM|PM))?)\s-\s'

    dates = re.findall(pattern, data)

    messages = re.split(pattern, data)
    # Keep only the message parts
    messages = messages[1:]  # drop the first empty/noise chunk
    messages = messages[1::2]  # take every 2nd element (skip dates)

    df = pd.DataFrame({'user_message': messages, 'date': dates})
    # Parse into datetime (auto detects 12h or 24h)
    df['date'] = pd.to_datetime(df['date'], errors='coerce', dayfirst=True)

    # Force standard format: "dd/mm/yyyy HH:MM:SS"
    df['date'] = df['date'].dt.strftime("%d/%m/%Y %H:%M:%S")
    df['date'] = pd.to_datetime(df['date'], format="%d/%m/%Y %H:%M:%S")

    # seperate users and messages
    users = []
    messages = []
    for message in df['user_message']:
        entry = re.split(r'([\w\W]+?):\s', message)
        if entry[1:]:  # user name
            users.append(entry[1])
            messages.append(entry[2])
        else:
            users.append('group_notification')
            messages.append(entry[0])

    df['users'] = users
    df['message'] = messages
    df.drop(columns=['user_message'], inplace=True)



    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute

    period = []
    for hour in df[['day_name', 'hour']]['hour']:
        if hour == 23:
            period.append(str(hour) + "-" + str('00'))
        elif hour == 0:
            period.append(str('00') + "-" + str(hour + 1))
        else:
            period.append(str(hour) + "-" + str(hour + 1))

    df['period'] = period


    return df
