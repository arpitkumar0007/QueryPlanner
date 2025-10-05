const express = require('express');
const { spawn } = require('child_process');
const bodyParser = require('body-parser');
const cors = require('cors');
const path = require('path');

const app = express();
const port = 5000;

app.use(cors());
app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, 'templates')));


const runPythonScript = (scriptPath, args) => {
    return new Promise((resolve, reject) => {
        const pythonProcess = spawn('/home/arpit/Desktop/DBMSproj/venv/bin/python3', [scriptPath, ...args], { cwd: __dirname });
        
        let data = '';
        let error = '';

        pythonProcess.stdout.on('data', (chunk) => {
            data += chunk.toString();
        });

        pythonProcess.stderr.on('data', (chunk) => {
            error += chunk.toString();
        });

        pythonProcess.on('close', (code) => {
            if (code !== 0) {
                return reject(new Error(`Python script exited with code ${code}: ${error}`));
            }
            try {
                if (!data) {
                    return reject(new Error('Python script returned no data.'));
                }
                resolve(JSON.parse(data));
            } catch (e) {
                reject(new Error('Failed to parse python script output'));
            }
        });
    });
};


app.post('/api/generate-tree', async (req, res) => {
    try {
        const result = await runPythonScript('optimizer.py', ['generate_tree', req.body.sql]);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});


app.post('/api/pushdown', async (req, res) => {
    try {
        const result = await runPythonScript('optimizer.py', ['pushdown', req.body.sql]);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});


app.post('/api/joinopt', async (req, res) => {
    try {
        const result = await runPythonScript('optimizer.py', ['joinopt', req.body.sql]);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});


app.post('/api/cost', async (req, res) => {
    try {
        const result = await runPythonScript('optimizer.py', ['cost', req.body.sql]);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});


app.get('/api/schema', async (req, res) => {
    try {
        const result = await runPythonScript('optimizer.py', ['schema']);
        res.json(result);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});


app.get('*', (req, res) => {
    res.sendFile(path.join(__dirname, 'templates', 'index.html'));
});


app.listen(port, () => {
    console.log(`Server is running on http://localhost:${port}`);
});