import './button.css'

const Button = ({ text, type, onClick, className }) => {
    return (
        <button
            className={`button ${className || ''}`}
            type={type || "button"}
            onClick={onClick}>
            {text}
        </button>
    );
}
export default Button;