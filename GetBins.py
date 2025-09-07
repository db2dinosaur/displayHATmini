# Class to manage fetching the next bin collection date from NNDC.
# Properties are:
# * Postcode
# * First line of address
# * Last captured
# * Bin collection dates as a string
#
from datetime import datetime,date,timedelta
import requests
import json
import time

class GetBins:
    def __init__(self,postcode,addrline1):
        self.postcode = postcode
        self.addrString = addrline1
        self.output = ""
        self.whenlastchecked = datetime.now() - timedelta(days=1)
        self.collections = ""
        self.forcecheck = False
        self.killed = False
        self.dead = True
        self.gathering = False
    
    def check(self):
        self.forcecheck = True

    def shutdown(self):
        self.killed = True

    def finished(self):
        return(self.dead)

    def lastchecked(self):
        return(self.whenlastchecked)

    def bindates(self):
        outstr = self.collections
        if self.gathering:
            outstr = "...checking..."
        return(outstr)

    def gather(self):
        self.gathering = True
        postcode = self.postcode
        addrString = self.addrString
        self.whenlastchecked = datetime.now()

        nncc = "https://forms.north-norfolk.gov.uk/xforms/Launch/New/BinDaysJourney"
        pcode = "https://forms.north-norfolk.gov.uk/xforms/AddressSearch/GetAddressList"
        gisdets = "https://forms.north-norfolk.gov.uk/xforms/AddressSearch/GetAddressForUprn"
        collections = "https://forms.north-norfolk.gov.uk/xforms/Address/Show/CollectionAddress"

        session = requests.Session()
        page = session.get(nncc)
        # search the page for the __RequestVerificationToken used later:
        stop = page.text.find('<input name="__RequestVerificationToken"')
        start = page.text.find('value="',stop) + 7
        stop = page.text.find('" />',start)
        rvtok = page.text[start:stop]
        # lookup addresses at our postcode
        raw = requests.Session()
        payload = {'postcode':postcode,'localSearch':'true'}
        addr = raw.post(pcode,data=payload)
        addrlist = json.loads(addr.text)
        # find addrString in list of addresses
        addrid = -1
        addrstr = ""
        for addrent in addrlist:
            ind = addrent['text'][0:len(addrString)]
            if ind == addrString:
                addrid = addrent['value']
                addrstr = addrent['text']
        if addrid == -1:
            self.collections = "ERROR - Didn't find '%s' in postcode '%s'" % (addrString,postcode)
            self.gathering = False
            return
        # lookup service IDs for this address
        GisUprn = addrid
        payload = { 'uprn':addrid,'localAddress':'true'}
        adets = raw.post(gisdets,payload)
        adetails = json.loads(adets.text)
        GisUsrn = adetails['bS7666USRN']
        GisTownName = adetails['townName']
        GisPostTown = adetails['postTown']
        GisPostCode = adetails['postcode']
        GisAddress = addrstr.replace(', ',',\n')
        payload = {'SearchPostcode':GisPostCode,
                'Address':GisUprn,
                'GisUprn':GisUprn,
                'GisUsrn':GisUsrn,
                'GisTownName':GisTownName,
                'GisPostTown':GisPostTown,
                'GisPostCode':GisPostCode,
                'GisAddress':GisAddress,
                'Address1':'',
                'Address2':'',
                'Address3':'',
                'Address4':'',
                'Postcode':'',
                'LocalSearch':'True',
                'ComponentMode':'False',
                'IsDirty':'True',
                '__RequestVerificationToken':rvtok
                }
        colls = session.post(collections,payload)
        # get the bins schedule for this address
        bins = session.get("https://forms.north-norfolk.gov.uk/xforms/BinDays/Show/BinDays",cookies=page.cookies)
        # search for "<li " and "</li>" pairs for results
        startstr = "<li "
        endstr = "</li>"
        st = bins.text.find(startstr)
        binct = 0
        output = ""
        while st > -1:
            en = bins.text.find(endstr,st)
            if en == -1:
                print("ERROR scanning HTML got list start but no list end at offset",st)
                print("...",bins.text[st:st+100])
                exit(8)
            en += len(endstr)
            binlist = bins.text[st:en]
            # parse the list entry:
            # <li ...>...Your next X bin collection is <strong>DATE</strong> </li>
            binname_st = binlist.find("Your next ") + 10
            binname_en = binlist.find(" bin ",binname_st)
            binname = binlist[binname_st:binname_en]
            bindate_st = binlist.find("<strong>",binname_en) + 8
            bindate_en = binlist.find("</strong>",bindate_st)
            bindate = binlist[bindate_st:bindate_en]
            output += "%-5s  %s\n" % (binname,bindate)
            st = bins.text.find(startstr,en)
            if st > -1 and bins.text.find("</ul>",en,st) > -1:
                st = -1
        self.collections = output
        self.gathering = False
        return

    def checkthread(self):
        self.killed = False
        self.dead = False
        while not self.killed:
            now = datetime.now()
            nowdate = date(now.year,now.month,now.day)
            thendate = date(self.whenlastchecked.year,self.whenlastchecked.month,self.whenlastchecked.day)
            if (nowdate != thendate) or self.forcecheck:
                self.gather()
                self.forcecheck = False
                self.whenlastchecked = now
            time.sleep(0.1)
        self.dead = True
