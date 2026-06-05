// // //  www-mail.cgi
// // //variabili e costanti globali
// // // come in cgi-lib.pl sono configurazioni
// // // buffersize = default buffer size when reading multipart;
// //maxboud = maximum boundary length to be encounterd
// headerrout =indicates whether the header has been printed
const url = "";
const buffersize = 8192;
const maxbound =   100;
const headerrout = 0;
const maxdata =  131072;
const title = "@_"
const writefile = 0;
const prefix = "cgi.js";
//variabili d'ambiente
const type = $ENV('CONTENT_TYPE');
const len = $ENV('CONTENT_LENGTH');
const meth  = $ENV('REQUEST_METHOD');
const string = $ENV('QUERY_STRING');
// coppie chiavi valori
const key = [A-Fa-f0-9];
const value = [A-Fa-f0-9];
// localData fa un check sui metodi e legge dati
// non prevedo funzioni MSDOS mentre cgi-lib.pl le prevedeva
function localData() {
    if(len > maxdata){
        console.log("Request to receive too much data:"+ len +"bytes" /n);
    }
    // check sui metodi
    if(!meth || meth == 'GET'){
        const type = 'application/x-www-form-urlencoded'; // caso normale di return
        const alt = 'multipart/form-data' ;// multipart code only if needed
        return type || alt;
    }else if (meth == 'HEAD' || meth == 'POST'){
        return string; 
    } else{
        console.log("Unknown request method:" + meth/n);
    }
    string.split[string];
    // splitta chiavi
    key.forEach(string => {
        key.split[key];
    });
    // splitta valori
    value.forEach(string => {
        value.split[value];
    });
    const assoc = key + value; 
    return assoc; 

}
// stampa html
function htmlTop(title){
   return `
<html>
<head>
<title>${title}</title>
</head>
<body>
<h1>${title}</h1>
`;
}