window.addEventListener('load', () => {
    sessionStorage.clear()

    const sessiontasks = sessionStorage.getItem('tasks')

    arrayTask = []

    if (sessiontasks) {

        // key exists — restore data
        const parsedTasks = JSON.parse(sessiontasks)
        // console.log(parsedTasks)
        parsedTasks[0].forEach((item, index) => {
            const task = parsedTasks[0][index].task
            arrayTask.push(task)


        }

        )
        addTask(arrayTask)
        // do something with it
    } else {
        // key doesn't exist
        console.log('no tasks in session')
    }
})

const addTask = (tasks) => {



    ///const tasks = Array.isArray(tasks) ? data.tasks : [] 



    // if (sessionStorage.getItem('tasks')) {
    //     console.log('exists')
    //     console.log((sessionStorage.getItem('tasks')))
    // } else {
    //     console.log('doesnt')

    // }

    let count = 0;
    tasks.forEach((task, index) => {
        count++
        const taskDiv = document.createElement('div')
        taskDiv.innerHTML = `
        
               
                    
                    <input type="checkbox" name='choice' class="w-6 h-6" type="radio">
                   
                    <div class="ms-12 flex flex-col">
                        <div>
                            <p id='task-content' >${task}</p>
                        </div>
                        <div class="flex mt-2">
                            <div class="flex items-center">
                                <img class="w-4" src="static/images/icons/user.png" alt="">
                                <p class="ms-1">You</p>
                            </div>
                            <div class="flex items-center ms-4">
                                <img class="w-4" src="static/images/icons/calendar.png" alt="">
                                <p class="ms-1">24/04/226</p>
                            </div>

                            <div class="ms-6 bg-[#5f02f6]/20 px-1 rounded ">
                                <p class="font-bold text-[#5f02f6]">AI</p>
                            </div>
                        </div>
            
                
                `
        taskDiv.classList.add('flex', 'mt-6', 'border', 'border-gray-300', 'p-4', 'rounded-2xl')
        const idSection = document.getElementById('task-form')
        idSection.appendChild(taskDiv)
        if (index == 2) {
            console.log('hingyy')
            const btn = document.createElement('button')
            btn.value = 'submit'
            btn.type = 'submit'
            btn.id = 'submit-btn'
            btn.innerText = 'submit'
            btn.classList.add('px-4', 'py-2', 'bg-blue-600', 'text-white', 'rounded-lg', 'text-sm', 'font-medium', 'hover:bg-blue-700', 'active:scale-95', 'transition-all', 'focus:ring-2', 'focus:ring-blue-500', 'focus:ring-offset-2', 'outline-none', 'mt-6')
            idSection.appendChild(btn)
        }




    })

    storeSessionTask(tasks)
}


const sendPrompt = async (idName) => {

    const selected = document.querySelector('input[name="choice"]:checked')



    console.log('sendPrompt fired')


    const prompt = document.getElementById(idName);


    // show spinner
    // document.getElementById('spinner').style.display = 'block';
    // document.getElementById('result').innerText = '';

    const spinner = document.getElementById('spinner')
    const btn = document.getElementById('send-btn')
    spinner.style.display = 'block'
    btn.disabled = true

    btn.classList.add('cursor-not-allowed', 'opacity-50')

    await new Promise(resolve => setTimeout(resolve, 1000))


    const response = await fetch('http://127.0.0.1:8000/genai/', {

        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': CSRF_TOKEN
        },
        body: JSON.stringify({ 'prompt': prompt.value })
    });

    const data = await response.json();

    spinner.style.display = 'none'
    btn.disabled = false
    btn.classList.remove('cursor-not-allowed', 'opacity-50')

    console.log(`response: ${data.response}`)

    addTask(data.response)

    console.log('success')


    submitChoice()



    // hide spinner, show result
    // document.getElementById('spinner').style.display = 'none';
    // document.getElementById('save-btn').style.display = 'block';
    // document.getElementById('prompt-id').value = data.id




    // document.getElementById('result').innerText = data.response;



    // addTask(data.response)

}




const storeSessionTask = (tasks) => {
    // sessionStorage.setItem('task', JSON.stringify({ name: 'John', id: 5 }))

    const taskArray = []

    tasks.forEach((task, index) => {
        taskArray.push({ index: index, task: task })
    })

    //Touching this line affects how you slice them when you call the function

    sessionStorage.setItem('tasks', JSON.stringify([taskArray]))
}



const sendChoice = async (arrayOptions, promptText) => {






    try {
        const response = await fetch('http://127.0.0.1:8000/choice/', {

            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': CSRF_TOKEN
            },
            body: JSON.stringify({ 'choice': arrayOptions, 'prompttext': promptText })
        });

        const data = await response.json()
        console.log(`datass ${data}`)

    } catch (error) {
        console.error(`error is {error}`)

    }

}
const submitChoice = () => {
    document.getElementById('submit-btn').addEventListener('click', (e) => {
        e.preventDefault()

        const selected = document.querySelectorAll('input[name="choice"]:checked')


        // console.log(`checked ${checked}`)

        // // get selected radio
        // const selected = document.querySelector('input[name="choice"]:checked')

        // check if user selected anything
        if (!selected) {
            alert('Please select an option')
            return
        }
        const arrayOptions = []
        console.log(selected)

        selected.forEach((item, index) => {
            const content = item.closest('div').querySelector('#task-content')
            console.log(content)
            arrayOptions.push(content.innerText)

        })

        console.log(`arrayOptions ${arrayOptions}`)


        // console.log('selected:', content.innerText)  // option1, option2, or option3

        const promptText = document.getElementById('submitPrompt')

        sendChoice(arrayOptions, promptText.value)
    })



}