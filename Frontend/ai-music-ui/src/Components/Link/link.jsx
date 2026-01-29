import './link.css'

function Link({ href, text }) {
    return (
        <a className="link" href={href}>{text}</a>
    );
}

export default Link